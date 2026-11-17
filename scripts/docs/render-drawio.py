#!/usr/bin/env python3
"""FR : Rend un fichier .drawio simple (rectangles, textes, fleches orthogonales) en PNG, hors ligne,
     sans envoyer le schema a un service externe. Suffisant pour les schemas BADGER ; l'export
     officiel depuis diagrams.net reste possible et donne un rendu plus fidele.
EN : Renders a simple .drawio file (rectangles, labels, orthogonal edges) to PNG, offline, without
     sending the diagram to any external service. Good enough for BADGER diagrams; the official
     diagrams.net export remains possible and looks nicer.

Usage : python3 scripts/docs/render-drawio.py docs/architecture/badger-architecture.drawio
Dependance / Dependency : Pillow (pip install pillow).
"""

import html
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow manquant / missing: pip install pillow")

SCALE = 1.5
MARGIN = 30


def parse_style(style):
    out = {}
    for part in (style or "").split(";"):
        if "=" in part:
            key, value = part.split("=", 1)
            out[key] = value
        elif part:
            out[part] = "1"
    return out


def load_font(size, bold=False):
    candidates = ["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(draw, text, font, max_width):
    lines = []
    for raw in text.split("\n"):
        words = raw.split(" ")
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if draw.textlength(trial, font=font) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def clean_label(value):
    value = html.unescape(value or "")
    return value.replace("<br>", "\n").replace("&#xa;", "\n")


def main(path):
    tree = ET.parse(path)
    root = tree.getroot().find(".//root")
    cells = {}
    for cell in root.findall("mxCell"):
        geo = cell.find("mxGeometry")
        cells[cell.get("id")] = (cell, geo)

    width = height = 0
    for cell, geo in cells.values():
        if cell.get("vertex") == "1" and geo is not None:
            width = max(width, float(geo.get("x", 0)) + float(geo.get("width", 0)))
            height = max(height, float(geo.get("y", 0)) + float(geo.get("height", 0)))

    img = Image.new("RGB", (int((width + 2 * MARGIN) * SCALE), int((height + 2 * MARGIN) * SCALE)), "white")
    draw = ImageDraw.Draw(img)

    def pt(x, y):
        return ((x + MARGIN) * SCALE, (y + MARGIN) * SCALE)

    # FR : d'abord les grands conteneurs (zones), puis les petites boites, pour que le texte reste visible.
    # EN : big containers (zones) first, then small boxes, so the text stays visible.
    vertices = [(c, g) for c, g in cells.values() if c.get("vertex") == "1" and g is not None]
    vertices.sort(key=lambda cg: -float(cg[1].get("width", 0)) * float(cg[1].get("height", 0)))

    boxes = {}
    for cell, geo in vertices:
        style = parse_style(cell.get("style"))
        x, y = float(geo.get("x", 0)), float(geo.get("y", 0))
        w, h = float(geo.get("width", 0)), float(geo.get("height", 0))
        boxes[cell.get("id")] = (x, y, w, h)
        label = clean_label(cell.get("value"))
        is_text = "text" in style and "fillColor" not in style
        if not is_text:
            fill = "#" + style.get("fillColor", "#ffffff").lstrip("#")
            stroke = "#" + style.get("strokeColor", "#000000").lstrip("#")
            if fill in ("#none", "#"):
                fill = None
            draw.rounded_rectangle([pt(x, y), pt(x + w, y + h)], radius=8 * SCALE, fill=fill, outline=stroke, width=2)
        size = int(float(style.get("fontSize", 12)) * SCALE)
        font = load_font(size, bold=style.get("fontStyle") == "1")
        lines = wrap(draw, label, font, (w - 16) * SCALE)
        line_h = size * 1.25
        total = line_h * len(lines)
        top_aligned = style.get("verticalAlign") == "top" or is_text
        ty = y * SCALE + MARGIN * SCALE + (6 * SCALE if top_aligned else max(0, (h * SCALE - total) / 2))
        for line in lines:
            if style.get("align") == "left":
                tx = (x + 10) * SCALE + MARGIN * SCALE
            else:
                tx = (x + w / 2) * SCALE + MARGIN * SCALE - draw.textlength(line, font=font) / 2
            draw.text((tx, ty), line, fill="black", font=font)
            ty += line_h

    def center(box_id):
        x, y, w, h = boxes[box_id]
        return x + w / 2, y + h / 2

    edge_font = load_font(int(10 * SCALE))
    for cell, geo in cells.values():
        if cell.get("edge") != "1":
            continue
        src, dst = cell.get("source"), cell.get("target")
        if src not in boxes or dst not in boxes:
            continue
        style = parse_style(cell.get("style"))
        points = [center(src)]
        if geo is not None:
            arr = geo.find("Array")
            if arr is not None:
                for p in arr.findall("mxPoint"):
                    points.append((float(p.get("x")), float(p.get("y"))))
        points.append(center(dst))
        color = "#" + style.get("strokeColor", "#000000").lstrip("#")
        width_px = int(float(style.get("strokeWidth", 1)) * SCALE)
        for a, b in zip(points, points[1:]):
            draw.line([pt(*a), pt(*b)], fill=color, width=max(1, width_px))
        # FR : pointe de fleche simple sur le dernier segment. / EN : simple arrow head on the last segment.
        (ax, ay), (bx, by) = points[-2], points[-1]
        dx, dy = bx - ax, by - ay
        length = max((dx * dx + dy * dy) ** 0.5, 1)
        ux, uy = dx / length, dy / length
        tip = (bx - ux * 10, by - uy * 10)
        left = (tip[0] - ux * 8 + uy * 5, tip[1] - uy * 8 - ux * 5)
        right = (tip[0] - ux * 8 - uy * 5, tip[1] - uy * 8 + ux * 5)
        draw.polygon([pt(*tip), pt(*left), pt(*right)], fill=color)
        label = clean_label(cell.get("value"))
        if label:
            mid = points[len(points) // 2] if len(points) > 2 else ((ax + bx) / 2, (ay + by) / 2)
            lines = label.split("\n")
            tw = max(draw.textlength(l, font=edge_font) for l in lines)
            th = 12 * SCALE * len(lines)
            mx, my = pt(*mid)
            draw.rectangle([mx - tw / 2 - 3, my - th / 2 - 2, mx + tw / 2 + 3, my + th / 2 + 2], fill="white")
            yy = my - th / 2
            for l in lines:
                draw.text((mx - draw.textlength(l, font=edge_font) / 2, yy), l, fill="black", font=edge_font)
                yy += 12 * SCALE

    out = Path(path).with_suffix(".png")
    img.save(out, optimize=True)
    print(f"{out} ({img.width}x{img.height})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: render-drawio.py <fichier.drawio>")
    main(sys.argv[1])
