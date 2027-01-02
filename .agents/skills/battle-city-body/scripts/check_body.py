"""Run in Blender on a saved base body. See sources.md for the hand ordering contract."""
from pathlib import Path
import hashlib
import json
import struct
import sys

import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree


def hand(file):
    data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != '5730fa9201682207319d26976f81fbf11c0678c62fb13dc97c1b819e3500ea9c':
        raise ValueError("Source GLB does not match the pinned hand")
    length = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20+length])

    def array(index):
        acc = gltf['accessors'][index]
        buf = gltf['bufferViews'][acc['bufferView']]
        pos = 28 + length + buf.get('byteOffset', 0) + acc.get('byteOffset', 0)
        count = acc['count'] * (3 if acc['type'] == 'VEC3' else 1)
        fmt = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[acc['componentType']]
        return np.frombuffer(data, fmt, count=count, offset=pos).reshape(-1, 3)

    vertices = []
    triangles = []
    for i, prim in enumerate(gltf['meshes'][0]['primitives']):
        if i == 5:  # decorative wire
            continue
        triangles.append(array(prim['indices']).astype(int) + sum(map(len, vertices)))
        vertices.append(array(prim['attributes']['POSITION']))
    points, remap = np.unique(np.vstack(vertices), axis=0, return_inverse=True)
    tris = remap.ravel()[np.vstack(triangles)]
    return points.astype(float) * 1000, {tuple(sorted(t)) for t in tris}


def distances(q):
    return np.linalg.norm(q[:, None, :] - q[None, :, :], axis=-1)


def run(src, output, scale):
    ref, triangles = hand(src)
    obj, = [o for o in bpy.context.scene.objects if o.type == 'MESH' and
            o.vertex_groups.get('Template.L') and o.vertex_groups.get('Template.R')]
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ev.data
    xyz = np.array([tuple(ev.matrix_world @ v.co) for v in mesh.vertices]) * 1000
    result = dict(height_mm=round(float(np.ptp(xyz[:, 2])), 4),
                  faces=sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH'),
                  body_vertices=len(mesh.vertices), hands={}, feet={})
    for side, sign in [('L', 1), ('R', -1)]:
        group = obj.vertex_groups['Template.'+side].index
        ids = [v.index for v in mesh.vertices if any(w.group == group for w in v.groups)]
        if len(ids) != len(ref):
            raise ValueError('Unexpected hand vertex count')
        index = {v: i for i, v in enumerate(ids)}
        actual = {tuple(sorted(index[i] for i in tri.vertices)) for tri in mesh.loop_triangles
                  if all(i in index for i in tri.vertices)}
        err = float(abs(distances(xyz[ids]) - distances(ref * scale)).max())
        if err > .001 or actual != triangles:
            raise ValueError(f'Hand {side} distance error {err} mm, {len(actual ^ triangles)} triangle differences')
        result['hands'][side] = dict(points=len(ids), triangles=len(actual), max_error_mm=err)
        sole = xyz[(sign*xyz[:, 0] > 0) & (xyz[:, 2] < 50)]
        t = (sole[:, 1] - sole[:, 1].min()) / np.ptp(sole[:, 1])
        heel = float(sole[t > .80, 2].min())
        ball = float(sole[(t > .075) & (t < .41), 2].min())
        if abs(heel) > .1 or abs(ball) > .1 or sole[:, 2].min() < -.01:
            raise ValueError(f'Inspect ground contact on {side}')
        result['feet'][side] = dict(heel_mm=heel, ball_mm=ball,
                                    grounded_points=int((sole[:, 2] < .1).sum()))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    bad = [(a, b) for a, b in tree.overlap(tree) if a < b and
           set(bm.faces[a].verts).isdisjoint(bm.faces[b].verts)]
    result['nonadjacent_intersections'] = len(bad)
    result['degenerate_faces'] = sum(f.calc_area() < 1e-12 for f in bm.faces)
    result['boundary_edges'] = sum(e.is_boundary for e in bm.edges)
    result['other_nonmanifold_edges'] = sum(not (e.is_boundary or e.is_manifold) for e in bm.edges)
    bm.free()
    print(result)
    if bad or result['degenerate_faces'] or result['other_nonmanifold_edges']:
        raise ValueError('Body mesh needs inspection')
    # Preserve polygon boundaries, including those on separate eyes and brows.
    # A tessellation diagonal must never count as a selectable edit edge.
    result['blend_sha256'] = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
    graph = bpy.context.evaluated_depsgraph_get()
    faces = {o.name: [list(p.vertices) for p in o.evaluated_get(graph).data.polygons]
             for o in bpy.context.scene.objects if o.type == 'MESH'}
    output.with_suffix('.topology.json').write_text(json.dumps(
        dict(blend_sha256=result['blend_sha256'], faces=faces)), encoding='utf8')
    output.write_text(json.dumps(result, indent=2), encoding='utf8')


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    run(Path(args[0]), Path(args[1]), float(args[2]) if len(args) > 2 else 1.0)
