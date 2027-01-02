"""Geometry checks in world millimetres for the neutral body. Run inside Blender."""
import numpy as np


# Lexicographic indices in the pinned, untransformed hand. Follow the wrist
# perimeter once and its corresponding rail ends one ring toward the palm.
CUFF = (0, 1, 3, 4, 6, 8, 10, 11, 9, 7, 5, 2)
PALM = (14, 16, 15, 17, 19, 20, 24, 25, 22, 18, 13, 12)


def next_ring(faces, ring, used):
    """Across the free side of each ring edge, follow the same quad rail."""
    outer = {}
    rim = set(ring)
    required = {frozenset((v, ring[i-1])) for i, v in enumerate(ring)}
    for face in faces:
        if len(face) != 4 or len(rim.intersection(face)) != 2:
            continue
        for i, v in enumerate(face):
            w = face[(i+1) % 4]
            if v in rim and w in rim and face[i-1] not in used and face[i-2] not in used:
                edge = frozenset((v, w))
                if edge not in required:
                    raise ValueError("crossed or duplicate wrist bridge")
                required.remove(edge)
                for a, b in ((v, face[i-1]), (w, face[i-2])):
                    if outer.setdefault(a, b) != b:
                        raise ValueError("wrist rails split")
    if required or len(set(outer.values())) != 12:
        raise ValueError("wrist requires 12 continuous quad rails")
    return [outer[v] for v in ring]


def wrist(xyz, faces, ids):
    cuff = [ids[i] for i in CUFF]
    palm = [ids[i] for i in PALM]
    used = set(ids)
    first = next_ring(faces, cuff, used)
    second = next_ring(faces, first, used.union(first))
    rings = xyz[[palm, cuff, first, second]]
    steps = np.diff(rings, axis=0)
    # Check each silhouette rail as well as the centre of the whole attachment.
    steps = np.concatenate((steps, steps.mean(axis=1, keepdims=True)), axis=1)
    lengths = np.linalg.norm(steps, axis=2)
    if lengths.min() < 1e-5:
        raise ValueError("collapsed wrist spacing")
    directions = steps / lengths[:, :, None]
    cosine = (directions[:-1] * directions[1:]).sum(axis=2)
    turns = np.degrees(np.arccos(np.clip(cosine, -1, 1)))
    for label, values, limit in (("rail", turns[:, :-1], 25), ("centre", turns[:, -1:], 15)):
        row, rail = np.unravel_index(values.argmax(), values.shape)
        if values[row, rail] > limit:
            where = "cuff" if row == 0 else "first arm ring"
            raise ValueError(f"wrist {label} {rail} turns {values[row, rail]:.1f} degrees at {where}")
    # Opposite vertices reveal a symmetric pinch that leaves the centre straight.
    diameters = np.linalg.norm(rings[:, :6] - rings[:, 6:], axis=2)
    low = np.minimum(diameters[:-2], diameters[2:])
    high = np.maximum(diameters[:-2], diameters[2:])
    if np.any(diameters[1:-1] < .90*low) or np.any(diameters[1:-1] > 1.10*high):
        raise ValueError("wrist diameter pinch or flare between neighboring rings")
    return dict(cuff=cuff, arm_rings=[first, second], turns_deg=turns.tolist(),
                diameters_mm=diameters.tolist())


def section(xyz, edges, z):
    a, b = xyz[edges].transpose(1, 0, 2)
    crosses = (a[:, 2] < z) != (b[:, 2] < z)
    a, b = a[crosses], b[crosses]
    if len(a) < 3:
        raise ValueError(f"missing ankle section at {z:.2f} mm")
    t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
    return np.ptp(a[:, :2] + t[:, None] * (b - a)[:, :2], axis=0)


def largest_patch(xyz, faces):
    """Measure one edge-connected support patch so a gap cannot inflate its span."""
    incident = {}
    for i, face in enumerate(faces):
        for j, v in enumerate(face):
            incident.setdefault(frozenset((v, face[j-1])), set()).add(i)
    unseen = set(range(len(faces)))
    patches = []
    while unseen:
        queue = [unseen.pop()]
        vertices = set()
        area = 0.
        while queue:
            face = faces[queue.pop()]
            vertices.update(face)
            x, y = xyz[face, :2].T
            area += abs(float(x @ np.roll(y, 1) - y @ np.roll(x, 1))) / 2
            for j, v in enumerate(face):
                adjacent = incident[frozenset((v, face[j-1]))] & unseen
                queue.extend(adjacent)
                unseen.difference_update(adjacent)
        patches.append((area, sorted(vertices)))
    return max(patches)


def foot(xyz, faces, sign):
    side = sign * xyz[:, 0] > 0
    low = side & (xyz[:, 2] < 50)
    if not low.any() or xyz[low, 2].min() < -.01:
        raise ValueError("missing foot or sole below floor")
    length = float(np.ptp(xyz[low, 1]))
    if length <= 0:
        raise ValueError("missing heel to toe length")
    t = (xyz[:, 1] - xyz[low, 1].min()) / length
    grounded = low & (xyz[:, 2] <= .1)
    pads = []
    edges = []
    for face in faces:
        if not all(side[v] for v in face):
            continue
        edges.extend((v, face[i-1]) for i, v in enumerate(face))
        if all(grounded[v] for v in face):
            pads.append(list(face))
    result = dict(length_mm=length, grounded_points=int(grounded.sum()))
    for pad, start, end in (("heel", .75, 1), ("ball", .12, .44)):
        region = low & (t >= start) & (t <= end)
        # Count actual flat polygon area. A low vertex or a knife edge has none.
        support = [f for f in pads if start <= t[f].mean() <= end]
        if not support or not region.any():
            raise ValueError(f"{pad} needs flat support faces")
        width = float(np.ptp(xyz[region, 0]))
        area, vertices = largest_patch(xyz, support)
        points = xyz[vertices]
        span = float(np.ptp(points[:, 0]))
        mid = xyz[region, 0].min() + width/2
        if (width <= 0 or span < .5 * width or area < .015 * width * length
                or points[:, 0].min() > mid - .15*width or points[:, 0].max() < mid + .15*width):
            raise ValueError(f"{pad} contact too narrow or small, span {span:.2f}/{width:.2f} mm, area {area:.2f} mm²")
        result[pad] = dict(span_mm=span, width_mm=width, area_mm2=area, vertices=vertices,
                           height_mm=float(points[:, 2].min()))
    result["ankle"] = {str(p): (section(xyz, edges, length*p/100) / length).tolist()
                       for p in (20, 30, 40)}
    return result
