"""Compare a character GLB to the Battle City production animation carrier."""
import argparse
import json
import math
import struct
from pathlib import Path


def profile(path):
    raw = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<4sIII4s", raw)
    if (magic, version, size, kind) != (b"glTF", 2, len(raw), b"JSON"):
        raise ValueError(f"{path} is not a complete GLB 2 file")
    doc = json.loads(raw[20:20 + length])
    nodes = doc["nodes"]
    parent = {child: n.get("name") for n in nodes for child in n.get("children", [])}
    if raw[24 + length:28 + length] != b"BIN\0":
        raise ValueError("Expected embedded binary data")
    for skin in doc["skins"]:
        acc = doc["accessors"][skin["inverseBindMatrices"]]
        view = doc["bufferViews"][acc["bufferView"]]
        if (acc["type"], acc["componentType"], acc["count"], view["buffer"]) != (
                "MAT4", 5126, len(skin["joints"]), 0) or "sparse" in acc:
            raise ValueError("Expected dense float bind matrices in buffer 0")
        offset = 28 + length + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        bones = {}
        for i, joint in enumerate(skin["joints"]):
            name = nodes[joint]["name"]
            mat = struct.unpack_from("<16f", raw, offset + i * view.get("byteStride", 64))
            if name in bones or not all(map(math.isfinite, mat)):
                raise ValueError(f"Invalid joint {name}")
            bones[name] = (parent.get(joint), mat)
        yield bones


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("body", type=Path)
    parser.add_argument("carrier", type=Path)
    args = parser.parse_args()
    reference, *others = profile(args.carrier)
    if len(reference) != 53 or "LeftLowerArm" not in reference:
        raise SystemExit("Expected the production 53-joint carrier")
    candidates = list(profile(args.body))
    if not candidates:
        raise SystemExit("Body has no skins")
    for bones in candidates + others:
        if reference.keys() != bones.keys():
            raise SystemExit(f"Joint mismatch {sorted(reference.keys() ^ bones.keys())}")
        for name, (parent, matrix) in reference.items():
            actual, values = bones[name]
            if actual != parent or max(abs(a-b) for a, b in zip(matrix, values)) > 1e-5:
                raise SystemExit(f"Parent or bind mismatch at {name}")
    print(f"Compatible 53-joint profile across {len(candidates)} body skin(s)")


if __name__ == "__main__":
    main()
