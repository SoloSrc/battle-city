"""Pair reference and evaluated wire crops. Check claims against saved polygon edges."""
from collections import defaultdict
import csv
import hashlib
from html import escape
import json
from urllib.parse import quote, urlsplit

# Minimum comparisons, not a prescription for vertex counts or a particular variant.
FEATURES = {
    "Mouth": ("lip surround", "corner return", "oral cavity"),
    "Jaw line": ("facial contour and crown", "jaw underside", "neck diagonal"),
    "Cheeks": ("orbit to cheek", "muzzle to ear"),
    "Eye socket": ("lid margin", "outer socket to temple", "inner socket to root"),
    "Spherical eye": ("iris boundary", "globe meridian"),
    "Eyebrow": ("brow ridge to forehead", "brow strip"),
    "Ear": ("helix", "inner fork", "root to skull", "behind ear to nape"),
    "Nose": ("bridge", "alar turn"),
    "Armpit": ("front fold", "rear fold"),
    "Shoulder": ("deltoid cap", "arm root to trunk"),
    "Chest area": ("sternum to pectoral fold",),
    "Upper arm": ("deltoid insertion to elbow",),
    "Elbow": ("elbow point", "inner crease"),
    "Lower arm": ("proximal mass to cuff",),
    "Lower arm to wrists": ("radial cuff", "ulnar cuff", "palm to forearm", "back of hand to forearm",
                            "thumb", "index", "middle", "ring", "little"),
    "Abdomen": ("rib margin to pelvis",),
    "Upper back": ("nape to scapula",),
    "Lower back": ("lumbar to sacrum",),
    "Waist": ("flank around waist",),
    "Crotch": ("bridge", "leg opening"),
    "Thigh contours": ("inner thigh", "outer sweep"),
    "Glutes": ("underfold", "nested arc", "cleft to thigh"),
    "Upper leg": ("hip to patella",),
    "Knee": ("patella border", "rear crease"),
    "Lower leg": ("tibial rail", "calf to Achilles"),
    "Ankle": ("inner ankle", "outer ankle", "Achilles to heel"),
    "Foot": ("instep", "heel to ball", "toe box", "across heel pad", "across ball"),
}
CLOSED = {"facial contour and crown", "lid margin", "lip surround", "iris boundary"}
FIELDS = ("part", "feature", "view", "reference_crop", "expected", "mesh_crop",
          "observed", "object", "trace")


def page(index):
    return f"loops-{index:02}.html"


def init_routes(out, parts):
    with (out / "routes.tsv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, FIELDS, delimiter="\t")
        writer.writeheader()
        for part in parts:
            for feature in FEATURES[part]:
                writer.writerow(dict(part=part, feature=feature))


def adjacency(faces):
    neighbors, corners = defaultdict(set), defaultdict(set)
    for face in faces:
        for i, v in enumerate(face):
            a, b = face[i-1], face[(i+1) % len(face)]
            neighbors[v].update((a, b))
            corners[v].add(frozenset((a, b)))
    return neighbors, corners


def check_path(graph, route):
    expected, observed = ([s.strip() for s in route[k].split(">")]
                          for k in ("expected", "observed"))
    if len(expected) < 3 or not all(expected):
        raise ValueError("record start, distinguishing event and endpoint")
    if expected != observed:
        raise ValueError(f"route differs: {route['expected']} vs {route['observed']}")
    ids = [int(i) for i in route["trace"].split()]
    closed = expected[0] == expected[-1]
    if route.get("feature") in CLOSED and not closed:
        raise ValueError("required loop must return to its start")
    if len(ids) < len(expected) or closed != (ids[0] == ids[-1]):
        raise ValueError("short trace or incorrect closure")
    unique = ids[:-1] if closed else ids
    if len(set(unique)) != len(unique) or len(unique) < 3:
        raise ValueError("trace doubles back or repeats a vertex")
    neighbors, corners = graph
    for a, b in zip(ids, ids[1:]):
        if b not in neighbors.get(a, ()):
            raise ValueError(f"missing edit edge {a} to {b}")
    walk = ids + [ids[1]] if closed else ids
    for a, v, b in zip(walk, walk[1:], walk[2:]):
        if len(neighbors[v]) == len(corners[v]) == 4 and frozenset((a, b)) in corners[v]:
            raise ValueError(f"switched rows at regular vertex {v}")
    return frozenset(tuple(sorted(edge)) for edge in zip(ids, ids[1:]))


def crop(out, src, remote=False):
    if remote and src.startswith("https://") and urlsplit(src).hostname:
        return escape(src, quote=True), None
    path = (out / src).resolve()
    if (not path.is_relative_to(out.resolve()) or not path.is_file()
            or not path.stat().st_size or path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp")):
        raise ValueError(f"missing local image or unsupported crop {src!r}")
    return quote(path.relative_to(out.resolve()).as_posix()), hashlib.sha256(path.read_bytes()).hexdigest()


def pair(out, route):
    ref, ref_hash = crop(out, route["reference_crop"], remote=True)
    mesh, mesh_hash = crop(out, route["mesh_crop"])
    if ref_hash == mesh_hash:
        raise ValueError("identical reference and mesh crops")
    r = {k: escape(v) for k, v in route.items()}
    return (f'<h2>{r["feature"]} · {r["view"]}</h2><section data-crops="{ref_hash} {mesh_hash}">'
            f'<div>Reference · {r["expected"]}<img src="{ref}" alt="Reference unavailable"></div>'
            f'<div>Saved wire · {r["observed"]}<img src="{mesh}" alt="Wire unavailable"></div>'
            f'</section><p>{r["object"]} · {r["trace"]}</p>')


def review(out, rows, pairs, blend):
    groups = {r["part"]: [] for r in rows}
    with (out / "routes.tsv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if not set(FIELDS).issubset(reader.fieldnames or ()):
            raise SystemExit("Missing route columns. See edge-loops.md.")
        for route in reader:
            if route["part"] not in groups or None in route or None in route.values():
                raise SystemExit(f"Invalid routes.tsv row {reader.line_num}")
            groups[route["part"]].append(route)

    graph_file = out / "geometry.topology.json"
    if not graph_file.is_file() or not (out / "geometry.json").is_file():
        raise SystemExit("Run check_body.py on the saved body with OUT/geometry.json first.")
    audit = json.loads((out / "geometry.json").read_text(encoding="utf8"))
    snapshot = json.loads(graph_file.read_text(encoding="utf8"))
    digest = snapshot.get("blend_sha256")
    if not digest or digest != audit.get("blend_sha256"):
        raise SystemExit("Geometry and topology are from different saves.")
    if not pairs and (not blend or not blend.is_file()
                      or hashlib.sha256(blend.read_bytes()).hexdigest() != digest):
        raise SystemExit("Missing or changed Blender file. Reopen and audit the delivery file.")
    graphs = {name: adjacency(faces) for name, faces in snapshot["faces"].items()}
    errors = []
    for i, row in enumerate(rows, 1):
        part = row["part"]
        routes = groups[part]
        missing = set(FEATURES[part]) - {r["feature"] for r in routes}
        if missing:
            errors.append(f"{part}: missing {', '.join(sorted(missing))}")
        if not pairs and row["status"] != "pass":
            errors.append(f"{part}: status {row['status']!r}")
        html = ('<!doctype html><meta charset="utf-8"><meta name="referrer" content="no-referrer">'
                '<style>body{font:16px system-ui;margin:2em}section{display:flex;gap:2em}'
                'div{flex:1;min-width:0}img{display:block;width:100%;margin-top:1em}</style>'
                f'<h1>{escape(part)}</h1><p>Blender SHA-256 · {escape(digest)}</p>')
        traced = {}
        for route in routes:
            label = f"{part} / {route['feature']}"
            if pairs and not route["mesh_crop"]:
                html += f"<p>{escape(label)} · awaiting mesh crop</p>"
                continue
            try:
                html += pair(out, route)
                if not pairs:
                    if not route["view"].strip() or route["object"] not in graphs:
                        raise ValueError("missing view or unknown evaluated object")
                    edges = check_path(graphs[route["object"]], route)
                    previous = traced.setdefault((route["object"], edges), route["feature"])
                    if previous != route["feature"]:
                        raise ValueError(f"same entire rail already used for {previous}")
            except ValueError as exc:
                errors.append(f"{label}: {exc}")
        path = out / page(i)
        if pairs:
            path.write_text(html, encoding="utf8")
        elif (row["loop_evidence"] != path.name or not path.is_file()
              or path.read_text(encoding="utf8") != html):
            errors.append(f"{part}: regenerate and inspect {path.name} with --pairs")
    if errors:
        raise SystemExit("\n".join(errors))
