"""Run on character-a-textured.blend, then independently import the GLB."""
import bpy, numpy as np, sys, os, json
from pathlib import Path
sys.path.append(os.environ['ASTRA_MESH_TOOLS'])
import shapely
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
out=root.parents[3]/'docs/requests/evidence/character-a-likeness'
def verify(title):
    charts={'main':[],'face':[]}
    info={}
    colors={'Body':'#0f766e','Hair':'#aa4810','Head':'#7c388b','Outfit':'#2857ab'}
    trees={}
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        m=obj.data
        coords=np.array([(obj.matrix_world@v.co)[:] for v in m.vertices])
        faces=np.array([t.vertices[:] for t in m.loop_triangles])
        name=obj.name
        trees[name]=BVHTree.FromPolygons(coords.tolist(),faces.tolist(),all_triangles=True)
        if title=='blend':
            intersections=[(a,b) for a,b in trees[name].overlap(trees[name]) if a<b and set(faces[a]).isdisjoint(faces[b])]
            print(name,'self',len(intersections),intersections[:3])
            assert not intersections
        ab,ac=(coords[faces[:,i]]-coords[faces[:,0]] for i in (1,2))
        areas=np.linalg.norm(np.cross(ab,ac),axis=1)/2
        assert min(areas)>0
        info[name]=len(faces)
        for i,t in enumerate(m.loop_triangles):
            material=m.materials[t.material_index].name
            key='face' if material.startswith('anime_face') else 'main'
            tex=np.array([m.uv_layers.active.data[j].uv[:] for j in t.loops])
            if key=='face':
                assert np.max(abs(tex[:,0]-(.5-5*coords[faces[i],0])))<.00001
            charts[key].append((name,tex,areas[i]))
    assert set(info)==set(colors) and sum(info.values())<=12000
    for k in ['Body','Head','Hair']:
        assert not trees['Outfit'].overlap(trees[k]),k
    result=dict(triangles=info,total=sum(info.values()))
    for k,entries in charts.items():
        xy=np.array([row[1] for row in entries])
        assert xy.min()>=0 and xy.max()<=1
        polys=shapely.polygons(xy)
        areas=shapely.area(polys)
        assert areas.min()>0
        a,b=shapely.STRtree(polys).query(polys)
        mask=a<b
        overlaps=shapely.area(shapely.intersection(polys[a[mask]],polys[b[mask]]))
        assert not (overlaps>1e-13).any(),(k,max(overlaps))
        result[k]=dict(coverage=float(areas.sum()),overlap_pairs=0,zero_area=0)
        if title=='blend':
            svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048" width="2048" height="2048"><rect width="2048" height="2048" fill="#f6f8fa"/>']
            for name,color in colors.items():
                cells=[p for n,p,_ in entries if n==name]
                if not cells:continue
                paths=['M'+' L'.join('%.3f %.3f'%(x*2048,2048-y*2048) for x,y in p)+'Z' for p in cells]
                for i in range(0,len(paths),100):
                    svg.append('<path fill="none" stroke="'+color+'" stroke-width="1.2" d="'+' '.join(paths[i:i+100])+'"/>')
            (out/('uv-'+k+'.svg')).write_text('\n'.join(svg+['</svg>']))
    print(title,result,flush=True)
    return result
result={'blend':verify('blend')}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root.parents[2]/'characters/benchmark/likeness/character_a_likeness.glb'))
result['glb']=verify('glb')
assert result['blend']['triangles']==result['glb']['triangles']
(out/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
