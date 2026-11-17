#!/usr/bin/env python3
"""FR : Petite bibliotheque de conception pour produire des schemas d'architecture draw.io de qualite
     professionnelle (bandes, conteneurs de zones, noeuds a icone officielle, connecteurs orthogonaux,
     legende, cartouche) et un lint elementaire (chevauchements, texte hors conteneur).
     Les icones AWS et Kubernetes utilisent les bibliotheques integrees de draw.io ; les logos des
     outils (Terraform, Ansible, Vault...) sont des SVG Simple Icons / CNCF embarques en base64.
EN : Small design library to produce professional draw.io architecture diagrams (bands, zone
     containers, official-icon nodes, orthogonal connectors, legend, title block) with a basic lint
     (overlaps, text outside its container). AWS and Kubernetes icons use draw.io built-in libraries;
     tool logos (Terraform, Ansible, Vault...) are Simple Icons / CNCF SVGs embedded as base64.

Rendu / Rendering : draw.io desktop, `draw.io.exe -x -f png -s 2 -b 20 -o out.png in.drawio`.
"""

import base64
import html
from pathlib import Path

# ---- Palette (voir ~/.claude/skills/architecture-diagrams/SKILL.md) -----------------------------
PALETTE = {
    "text": "#1E1E1E",
    "muted": "#5F6B7A",
    "line": "#5F6B7A",
    "band_fill": "#FFFFFF",
    "band_stroke": "#D9DEE4",
    "internet_fill": "#FDEDEC",
    "internet_stroke": "#C0392B",
    "ci_fill": "#FFF6DD",
    "ci_stroke": "#D9A531",
    "onprem_fill": "#EEF3FA",
    "onprem_stroke": "#1F497D",
    "cloud_fill": "#F3F9F0",
    "cloud_stroke": "#3C8D2F",
    "vpc_stroke": "#248814",
    "public_fill": "#F2F6E8",
    "public_stroke": "#7AA116",
    "private_fill": "#E6F2F8",
    "private_stroke": "#147EBA",
    "data_fill": "#FBEFEF",
    "data_stroke": "#B03A2E",
    "gov_fill": "#F4EEF9",
    "gov_stroke": "#7B4FA1",
    "tunnel": "#7B4FA1",
    "aws_orange": "#FF9900",
    "k8s_blue": "#326CE5",
}

FONT = "fontFamily=Helvetica;fontColor=%s;" % PALETTE["text"]


class Diagram:
    """FR : Accumule les cellules mxGraph et ecrit le fichier .drawio. / EN : Accumulates mxGraph cells and writes the .drawio file."""

    def __init__(self, name, width=1654, height=1169, icon_dir=None):
        self.name = name
        self.width = width
        self.height = height
        self.cells = []
        self.boxes = {}  # id -> (x, y, w, h, parent, is_container)
        self.icon_dir = Path(icon_dir) if icon_dir else None
        self._n = 0

    # ---- primitives ------------------------------------------------------------------------------
    def _id(self, prefix):
        self._n += 1
        return f"{prefix}{self._n}"

    def _esc(self, value):
        return html.escape(value, quote=True).replace("\n", "&#xa;")

    def vertex(self, cell_id, value, style, x, y, w, h, parent="1", container=False):
        self.cells.append(
            f'<mxCell id="{cell_id}" value="{self._esc(value)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )
        self.boxes[cell_id] = (x, y, w, h, parent, container)
        return cell_id

    def absolute(self, cell_id):
        """FR : Position absolue d'une cellule (les enfants sont relatifs au parent). / EN : Absolute position."""
        x, y, w, h, parent, _ = self.boxes[cell_id]
        while parent not in ("0", "1"):
            px, py, _, _, parent, _ = self.boxes[parent]
            x += px
            y += py
        return x, y, w, h

    # ---- composants ------------------------------------------------------------------------------
    def title_block(self, title, subtitle, meta):
        self.vertex(self._id("t"), title, "text;html=1;align=left;verticalAlign=middle;fontSize=20;fontStyle=1;" + FONT, 40, 14, 1040, 30)
        self.vertex(self._id("t"), subtitle, "text;html=1;align=left;verticalAlign=middle;fontSize=11;fontColor=%s;fontFamily=Helvetica;" % PALETTE["muted"], 40, 46, 1040, 20)
        self.vertex(self._id("t"), meta, "text;html=1;align=right;verticalAlign=middle;fontSize=10;fontColor=%s;fontFamily=Helvetica;" % PALETTE["muted"], self.width - 520, 18, 480, 44)

    def band(self, cell_id, title, x, y, w, h, fill=None, stroke=None, parent="1", dashed=False, title_color=None):
        fill = fill or PALETTE["band_fill"]
        stroke = stroke or PALETTE["band_stroke"]
        style = (
            f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;"
            f"verticalAlign=top;align=left;spacingLeft=12;spacingTop=4;fontSize=12;fontStyle=1;"
            f"fontFamily=Helvetica;fontColor={title_color or stroke};container=1;collapsible=0;"
            + ("dashed=1;dashPattern=8 4;" if dashed else "")
        )
        return self.vertex(cell_id, title, style, x, y, w, h, parent=parent, container=True)

    def aws_group(self, cell_id, title, x, y, w, h, kind="vpc", parent="1"):
        """FR : Conteneur au style AWS (VPC, sous-reseau public ou prive). / EN : AWS-style group container."""
        kinds = {
            "vpc": ("mxgraph.aws4.group_vpc", PALETTE["vpc_stroke"], "none", 0),
            "public": ("mxgraph.aws4.group_security_group", PALETTE["public_stroke"], PALETTE["public_fill"], 0),
            "private": ("mxgraph.aws4.group_security_group", PALETTE["private_stroke"], PALETTE["private_fill"], 0),
            "region": ("mxgraph.aws4.group_region", PALETTE["private_stroke"], "none", 1),
            "account": ("mxgraph.aws4.group_account", "#CD2264", "none", 0),
        }
        icon, stroke, fill, dashed = kinds[kind]
        style = (
            f"points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],[0,0.5],[0,0.25]];"
            f"outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;fontSize=11;fontStyle=1;container=1;collapsible=0;"
            f"pointerEvents=0;recursiveResize=0;shape=mxgraph.aws4.group;grIcon={icon};strokeColor={stroke};fillColor={fill};"
            f"verticalAlign=top;align=left;spacingLeft=30;fontColor={stroke};dashed={dashed};fontFamily=Helvetica;"
        )
        return self.vertex(cell_id, title, style, x, y, w, h, parent=parent, container=True)

    def aws_icon(self, cell_id, label, res_icon, x, y, parent="1", size=48, color=None, label_width=100):
        """FR : Ressource AWS (icone officielle draw.io). / EN : AWS resource (draw.io official icon)."""
        color = color or PALETTE["aws_orange"]
        style = (
            f"sketch=0;points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];"
            f"outlineConnect=0;fontColor={PALETTE['text']};gradientColor=none;fillColor={color};strokeColor=none;dashed=0;"
            f"verticalLabelPosition=bottom;verticalAlign=top;align=center;html=1;fontSize=9;fontFamily=Helvetica;"
            f"shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{res_icon};labelWidth={label_width};whiteSpace=wrap;"
        )
        return self.vertex(cell_id, label, style, x, y, size, size, parent=parent)

    def k8s_icon(self, cell_id, label, pr_icon, x, y, parent="1", size=48, label_width=100):
        style = (
            f"aspect=fixed;sketch=0;html=1;dashed=0;whiteSpace=wrap;verticalLabelPosition=bottom;verticalAlign=top;"
            f"align=center;fillColor={PALETTE['k8s_blue']};strokeColor=#ffffff;fontColor={PALETTE['text']};fontSize=9;fontFamily=Helvetica;"
            f"shape=mxgraph.kubernetes.icon;prIcon={pr_icon};labelWidth={label_width};"
        )
        return self.vertex(cell_id, label, style, x, y, size, size, parent=parent)

    def cisco_icon(self, cell_id, label, pr_icon, x, y, parent="1", size=48, color="#1F497D", label_width=110):
        """FR : Equipement reseau generique (pare-feu, routeur, commutateur). / EN : Generic network device."""
        style = (
            f"shape=mxgraph.cisco19.rect;prIcon={pr_icon};fillColor={color};strokeColor=none;html=1;"
            f"verticalLabelPosition=bottom;verticalAlign=top;align=center;fontColor={PALETTE['text']};fontSize=9;fontFamily=Helvetica;labelWidth={label_width};whiteSpace=wrap;"
        )
        return self.vertex(cell_id, label, style, x, y, size, size, parent=parent)

    def logo(self, cell_id, label, slug, x, y, parent="1", size=44, label_width=110):
        """FR : Logo SVG embarque (Simple Icons, CNCF). / EN : Embedded SVG logo (Simple Icons, CNCF)."""
        path = self.icon_dir / f"{slug}.svg"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        style = (
            f"shape=image;image=data:image/svg+xml,{data};imageAspect=1;html=1;verticalLabelPosition=bottom;"
            f"verticalAlign=top;align=center;fontColor={PALETTE['text']};fontSize=9;fontFamily=Helvetica;labelWidth={label_width};whiteSpace=wrap;"
        )
        return self.vertex(cell_id, label, style, x, y, size, size, parent=parent)

    def box(self, cell_id, label, x, y, w, h, parent="1", fill="#FFFFFF", stroke=None, bold=False, size=10, align="center"):
        stroke = stroke or PALETTE["band_stroke"]
        style = (
            f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;"
            f"align={align};verticalAlign=middle;spacing=4;fontSize={size};fontFamily=Helvetica;fontColor={PALETTE['text']};"
            + ("fontStyle=1;" if bold else "")
        )
        return self.vertex(cell_id, label, style, x, y, w, h, parent=parent)

    def note(self, cell_id, text, x, y, w, h, parent="1", size=9, align="left", color=None):
        style = f"text;html=1;whiteSpace=wrap;align={align};verticalAlign=top;fontSize={size};fontFamily=Helvetica;fontColor={color or PALETTE['muted']};"
        return self.vertex(cell_id, text, style, x, y, w, h, parent=parent)

    def step(self, cell_id, number, x, y, parent="1", color="#1F497D"):
        """FR : Pastille numerotee. / EN : Numbered badge."""
        style = f"ellipse;whiteSpace=wrap;html=1;aspect=fixed;fillColor={color};strokeColor=none;fontColor=#FFFFFF;fontStyle=1;fontSize=11;fontFamily=Helvetica;"
        return self.vertex(cell_id, str(number), style, x, y, 24, 24, parent=parent)

    def edge(self, source, target, label="", kind="data", points=None, exit_side=None, entry_side=None, parent="1", label_pos=None):
        """FR : Connecteur orthogonal. kind : data | admin | monitor | tunnel | flow. / EN : Orthogonal connector."""
        styles = {
            "data": f"strokeColor={PALETTE['line']};strokeWidth=1.5;",
            "admin": f"strokeColor={PALETTE['ci_stroke']};strokeWidth=1.5;dashed=1;dashPattern=6 3;",
            "monitor": f"strokeColor={PALETTE['private_stroke']};strokeWidth=1.2;dashed=1;dashPattern=2 3;",
            "tunnel": f"strokeColor={PALETTE['tunnel']};strokeWidth=4;startArrow=block;startFill=1;",
            "flow": f"strokeColor={PALETTE['onprem_stroke']};strokeWidth=2;",
        }
        sides = {"n": "exitX=0.5;exitY=0;", "s": "exitX=0.5;exitY=1;", "e": "exitX=1;exitY=0.5;", "w": "exitX=0;exitY=0.5;"}
        esides = {"n": "entryX=0.5;entryY=0;", "s": "entryX=0.5;entryY=1;", "e": "entryX=1;entryY=0.5;", "w": "entryX=0;entryY=0.5;"}
        style = (
            "edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;"
            f"fontSize=9;fontFamily=Helvetica;fontColor={PALETTE['text']};labelBackgroundColor=#FFFFFF;labelBorderColor=none;"
            + styles[kind]
            + (sides[exit_side] if exit_side else "")
            + (esides[entry_side] if entry_side else "")
        )
        cell_id = self._id("e")
        # FR : label_pos entre -1 (depart) et 1 (arrivee) place l'etiquette le long du trace.
        # EN : label_pos between -1 (start) and 1 (end) places the label along the path.
        geometry = '<mxGeometry relative="1" as="geometry">' if label_pos is None else f'<mxGeometry relative="1" x="{label_pos}" as="geometry">'
        if points:
            geometry += "<Array as=\"points\">" + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points) + "</Array>"
        geometry += "</mxGeometry>"
        self.cells.append(
            f'<mxCell id="{cell_id}" value="{self._esc(label)}" style="{style}" edge="1" parent="{parent}" source="{source}" target="{target}">{geometry}</mxCell>'
        )
        return cell_id

    def legend(self, x, y, entries, title="Legende / Legend", w=330, cell_id=None):
        """FR : entries = [(fill, stroke, dashed, texte)]. / EN : entries = [(fill, stroke, dashed, text)]."""
        row_h = 20
        h = 30 + row_h * len(entries) + 8
        lid = self.band(cell_id or self._id("legend"), title, x, y, w, h, fill="#FFFFFF", stroke=PALETTE["band_stroke"], title_color=PALETTE["muted"])
        for i, (fill, stroke, dashed, text) in enumerate(entries):
            yy = 28 + i * row_h
            if fill == "line":
                self.vertex(self._id("lg"), "", f"line;strokeWidth=3;strokeColor={stroke};html=1;" + ("dashed=1;" if dashed else ""), 14, yy + 8, 30, 4, parent=lid)
            else:
                self.vertex(self._id("lg"), "", f"rounded=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;html=1;" + ("dashed=1;" if dashed else ""), 14, yy + 2, 30, 14, parent=lid)
            self.note(self._id("lg"), text, 52, yy, w - 60, row_h, parent=lid, size=9, color=PALETTE["text"])
        return lid

    # ---- lint ------------------------------------------------------------------------------------
    def lint(self):
        """FR : Signale les noeuds freres qui se chevauchent et les enfants qui debordent de leur parent.
        EN : Reports overlapping sibling nodes and children overflowing their parent."""
        problems = []
        ids = [i for i in self.boxes if not self.boxes[i][5]]
        for i, a in enumerate(ids):
            ax, ay, aw, ah = self.absolute(a)
            for b in ids[i + 1 :]:
                if self.boxes[a][4] != self.boxes[b][4]:
                    continue
                bx, by, bw, bh = self.absolute(b)
                if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                    problems.append(f"chevauchement / overlap: {a} et {b}")
        for cid, (x, y, w, h, parent, _) in self.boxes.items():
            if parent in ("0", "1"):
                continue
            _, _, pw, ph = self.absolute(parent)
            if x < 0 or y < 0 or x + w > pw + 1 or y + h > ph + 1:
                problems.append(f"deborde du parent / overflows parent: {cid} dans {parent}")
        return problems

    # ---- sortie ----------------------------------------------------------------------------------
    def write(self, path):
        xml = (
            '<mxfile host="app.diagrams.net" agent="BADGER archlib" version="24.0.0" type="device">'
            f'<diagram id="{self.name}" name="{self.name}">'
            f'<mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" '
            f'page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" background="#FFFFFF" math="0" shadow="0">'
            '<root><mxCell id="0"/><mxCell id="1" parent="0"/>'
            + "".join(self.cells)
            + "</root></mxGraphModel></diagram></mxfile>"
        )
        Path(path).write_text(xml, encoding="utf-8", newline="\n")
        return path
