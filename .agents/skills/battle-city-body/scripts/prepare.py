"""Pin a source pair and create or check the ordered anatomy review log."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

import loop_review

FILES = {
    "male": ("male-base-mesh/source/MaleBaseMesh.fbx", "4f608c5500ab9df26ab5de5dadce9ea0b44d8f8b5011badc8dc5490a7ac0e7a5"),
    "female": ("female-base-mesh/source/FemaleBaseMesh.fbx", "b2b5c1729eacae4ee345a4af98f4d8315ee8234244ce60f59175d851ea4a99b8"),
    "hand": ("hand-model-base-mesh/source/Hand_Sketchfab.glb", "5730fa9201682207319d26976f81fbf11c0678c62fb13dc97c1b819e3500ea9c"),
}
FIELDS = ["part", "source", "finding", "decision", "evidence", "limitation"]
FIELDS += ["character_reference", "loop_reference", "anatomy_check", "loop_check",
           "landmark_check", "loop_evidence", "landmark_evidence", "status"]
guide = Path(__file__).resolve().parents[1] / "anatomy.md"
parts = re.findall(r"^\d+\. \*\*(.+?)\*\*", guide.read_text(encoding="utf8"), re.M)
if len(parts) != 27 or set(parts) != set(loop_review.FEATURES):
    sys.exit("Check the anatomy guide and loop_review.FEATURES together.")


def prepare(variant, root, out):
    manifest = {}
    for key in (variant, "hand"):
        rel, expected = FILES[key]
        src = root / rel
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        if digest != expected:
            sys.exit(f"Unrecognized source {src}. Verify version and topology before using any mapping.")
        credit = (src.parents[1] / "Credits.txt").read_text(encoding="utf-8-sig").strip()
        manifest[key] = dict(path=rel, sha256=digest, credit=credit)
    out.mkdir(parents=True, exist_ok=False)
    (out / "sources.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    init_review(out)


def init_review(out):
    with (out / "review.tsv").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, FIELDS, delimiter="\t")
        writer.writeheader()
        writer.writerows({"part": p, "status": "open", "loop_evidence": loop_review.page(i)}
                         for i, p in enumerate(parts, 1))
    loop_review.init_routes(out, parts)


def check(out, blend=None, *, pairs=False):
    with (out / "review.tsv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        missing = [key for key in FIELDS if key not in (reader.fieldnames or [])]
        if missing:
            sys.exit("Incomplete or legacy review. Add columns and recheck the mesh using "
                     "edge-loops.md before claiming coverage. Missing " + ", ".join(missing))
        rows = list(reader)
    if [r["part"] for r in rows] != parts:
        sys.exit("Review rows missing, duplicated or out of order.")
    loop_review.review(out, rows, pairs, blend)
    if pairs:
        print("Open the paired pages and inspect each reference beside the saved wire.")
        return
    for row in rows:
        for field in FIELDS[1:]:
            if field == "limitation":
                continue
            if not (row.get(field) or "").strip():
                sys.exit(f"Missing {field} for {row['part']}")
        for field in ("evidence", "loop_evidence", "landmark_evidence"):
            path = out / row[field]
            if not path.is_file() or not path.stat().st_size:
                sys.exit(f"Missing {field} for {row['part']} at {path}")
    print(f"{len(parts)} records marked pass. Recorded routes and saved connectivity checked. "
          "Visual correspondence requires manual inspection.")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--pairs":
        check(Path(sys.argv[2]), pairs=True)
    elif len(sys.argv) == 4 and sys.argv[1] == "--check":
        check(Path(sys.argv[2]), Path(sys.argv[3]))
    elif len(sys.argv) == 4 and sys.argv[1] in ("male", "female"):
        prepare(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        sys.exit("prepare.py male|female ROOT OUT  or  prepare.py --pairs OUT  or  prepare.py --check OUT BODY.blend")
