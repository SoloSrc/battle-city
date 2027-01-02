"""Render an aligned comparison from visible landmarks. Requires Pillow 10.1+."""
import json
from math import dist, isfinite
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont


def compare(spec, output):
    data = json.loads(spec.read_text(encoding="utf-8-sig"))
    panels = data["panels"]
    if len(panels) < 2:
        raise ValueError("Supply the reference first and at least one model.")
    names = list(panels[0]["measures"])
    if not names:
        raise ValueError("Supply a distance to measure.")
    prepared = []
    left = right = top = bottom = 0
    for panel in panels:
        if set(panel["measures"]) != set(names):
            raise ValueError("Use the same measurements for every panel.")
        image = Image.open(spec.parent / panel["image"]).convert("RGBA")

        def point(x, y):
            if not (0 <= x < image.width and 0 <= y < image.height):
                raise ValueError(f"Landmark outside {panel['image']}")
            return x, y

        x, y = point(*panel["anchor"])
        segments = [panel["span"]] + [panel["measures"][name] for name in names]
        lengths = [dist(point(*a), point(*b)) for a, b in segments]
        if not isfinite(lengths[0]) or lengths[0] <= 0:
            raise ValueError("Scale span must have positive length.")
        span = lengths[0]
        left = max(left, x / span)
        right = max(right, (image.width - x) / span)
        top = max(top, y / span)
        bottom = max(bottom, (image.height - y) / span)
        prepared.append((image, x, y, span, segments, [v / span for v in lengths[1:]]))

    width, height = 480, 540
    scale = min(width / (left + right), height / (top + bottom))
    cx = (width + (left - right) * scale) / 2
    cy = (height + (top - bottom) * scale) / 2
    sheet = Image.new("RGB", (width * len(panels), height + 110 + 30 * len(names)), "#183149")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    colors = ["#00766b", "#be3c24", "#3355bc", "#892a93"]
    report = []
    for index, (image, x, y, span, segments, ratios) in enumerate(prepared):
        offset = index * width
        factor = span / scale
        tile = image.transform((width, height), Image.Transform.AFFINE,
                               (factor, 0, x - factor * cx, 0, factor, y - factor * cy),
                               Image.Resampling.BICUBIC)
        base = Image.new("RGB", tile.size, "#e1e8ef")
        base.paste(tile, mask=tile.getchannel("A"))
        sheet.paste(base, (offset, 50))
        label = panels[index]["label"]
        draw.text((offset + 16, 13), label, font=font, fill="white")
        for pos in range(0, width, 12):
            draw.line((offset + pos, 50 + cy, offset + pos + 6, 50 + cy), fill="#287582", width=2)
        for a, b in prepared[0][4][1:]:
            if a[0] == b[0]:
                guide_y = 50 + cy + (b[1] - prepared[0][2]) * scale / prepared[0][3]
                for pos in range(0, width, 12):
                    draw.line((offset + pos, guide_y, offset + pos + 6, guide_y), fill="#287582", width=2)
        for i, segment in enumerate(segments):
            pts = [(offset + cx + (a - x) / factor, 50 + cy + (b - y) / factor) for a, b in segment]
            color = colors[i % len(colors)]
            draw.line(pts, fill=color, width=2)
            for a, b in pts:
                draw.ellipse((a - 3, b - 3, a + 3, b + 3), fill=color)
        draw.text((offset + 16, height + 62), data["scale_name"] + " = 1.00x", font=font, fill="#a6e8db")
        values = {}
        for i, (name, ratio) in enumerate(zip(names, ratios)):
            ref = prepared[0][-1][i]
            change = 100 * (ratio / ref - 1) if ref else None
            suffix = f"  ({change:+.1f}%)" if index and change is not None else ""
            values[name] = {"ratio": ratio, "difference": ratio - ref, "percent": change}
            yy = height + 94 + 30 * i
            draw.rectangle((offset + 16, yy + 4, offset + 27, yy + 15), fill=colors[(i + 1) % len(colors)])
            draw.text((offset + 36, yy), f"{name}  {ratio:.2f}x{suffix}", fill="white", font=font)
        report.append({"label": label, "dimensions": image.size, "scale_pixels": span, "values": values})
    sheet.save(output)
    output.with_suffix(".ratios.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("compare_landmarks.py INPUT.json OUTPUT.png")
    compare(Path(sys.argv[1]), Path(sys.argv[2]))
