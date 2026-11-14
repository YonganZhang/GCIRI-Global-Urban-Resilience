"""Correct the author-supplied Figure 1 PowerPoint to match the implemented GCIRI workflow (2026-10-17).

The author's slide is kept unchanged; a corrected copy is written with:
- Stage 1 marked optional (author decision: the MCP/Skill/City Factor Evaluator chain is kept);
- Stage 2 renamed to the multi-agent council, Grok/Claude replaced by GLM/Moonshot, and the review
  row redrawn as R1 independent rating, R2 shared reasoning and cross-check, Consul exclusion and
  confidence-weighted aggregation; PRS removed from the Stage 2 output;
- city outputs renamed GCIRI and two typographic errors fixed. Stage 0, Stage 3 boxes and Stage 4
  boxes are otherwise unchanged.
Slides are rendered with LibreOffice at their stored PowerPoint geometry, cropped to the figure
area (vector PDF and 300 dpi PNG) and stacked into a before/after comparison with the changed
regions outlined. With --render, an author-edited slide is rendered instead of the scripted copy;
--update-logos then puts the Claude logo on the Stage 1 agent and a Gemini logo at the Consul.

Usage (project root; needs python-pptx, pypdf and Pillow, e.g. ~/envs/png2pptx):
  ~/envs/png2pptx/bin/python _code/plotting_v28_full5862/figure1_pptx_corrections.py --out <dir> [--render <pptx> [--update-logos]]
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "_paper/gciri_full5862_spine_20260704/figure1_author_source_20260817/fig1_method_architecture_author_editable_20260813.pptx"
LOGOS = {"zhipu-color.png": "GLM (Zhipu AI)", "moonshot.png": "Moonshot AI"}
LOGO_URL = "https://unpkg.com/@lobehub/icons-static-png@latest/light/{}"
CROP = (690000, 1130000, 11180000, 6850000)  # figure area of the slide in EMU (left, top, right, bottom)
DPI = 300
EMU_PER_INCH = 914400


def find_shapes(slide) -> dict:
    found = {}

    def walk(shapes):
        for shape in shapes:
            found[shape.shape_id] = shape
            if shape.shape_type == 6:
                walk(shape.shapes)
    walk(slide.shapes)
    return found


def rewrite_paragraphs(shape, lines: list[str]) -> None:
    """Replace paragraph texts while keeping the first run's formatting of each paragraph."""
    paragraphs = shape.text_frame.paragraphs
    for paragraph, line in zip(paragraphs, lines):
        runs = paragraph.runs
        runs[0].text = line
        for run in runs[1:]:
            run._r.getparent().remove(run._r)
    for paragraph in paragraphs[len(lines):]:
        paragraph._p.getparent().remove(paragraph._p)


def apply_box(shape, left: int, width: int) -> None:
    """Fix a text box to a horizontal region and centre its text."""
    shape.left, shape.width = left, width
    frame = shape.text_frame
    frame.word_wrap = False
    frame.auto_size = MSO_AUTO_SIZE.NONE
    for paragraph in frame.paragraphs:
        paragraph.alignment = PP_ALIGN.CENTER


def compute_absolute_box(shape, groups: list) -> tuple[int, int, int, int]:
    """Slide-space (left, top, right, bottom) of a shape nested in the given groups (outermost last)."""
    left, top, right, bottom = shape.left, shape.top, shape.left + shape.width, shape.top + shape.height
    for group in groups:
        xfrm = group._element.grpSpPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm")
        sx, sy = xfrm.ext.cx / xfrm.chExt.cx, xfrm.ext.cy / xfrm.chExt.cy

        def mx(v, xfrm=xfrm, sx=sx):
            return xfrm.off.x + (v - xfrm.chOff.x) * sx

        def my(v, xfrm=xfrm, sy=sy):
            return xfrm.off.y + (v - xfrm.chOff.y) * sy
        left, right, top, bottom = mx(left), mx(right), my(top), my(bottom)
    return int(left), int(top), int(right), int(bottom)


def apply_logo(slide, picture, image: Path, size: int) -> None:
    centre_x, centre_y = picture.left + picture.width // 2, picture.top + picture.height // 2
    picture._element.getparent().remove(picture._element)
    slide.shapes.add_picture(str(image), centre_x - size // 2, centre_y - size // 2, size, size)


def load_logos(directory: Path) -> dict[str, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    for name in LOGOS:
        path = directory / name
        if not path.exists():
            urllib.request.urlretrieve(LOGO_URL.format(name), path)
    return {name: directory / name for name in LOGOS}


def apply_corrections(source: Path, target: Path, logos: dict[str, Path]) -> list[tuple[int, int, int, int]]:
    """Write the corrected slide and return the changed regions in slide EMU."""
    deck = Presentation(str(source))
    slide = deck.slides[0]
    s = find_shapes(slide)
    changed = []

    # Stage 1: the author's retrieval-augmented profiling chain is kept; only marked optional
    rewrite_paragraphs(s[42], ["Stage 1 (optional):", "RETRIEVAL-", "AUGMENTED", "CITY PROFILING"])
    apply_box(s[295], 11200000, 980000)  # slide side note stays outside the cropped figure area
    changed.append((723709, 2067169, 2502499, 2996894))

    # Stage 2: multi-agent council, roster and review flow
    rewrite_paragraphs(s[147], ["Stage 2:", "MULTI-AGENT", "COUNCIL", "ESTIMATION"])
    rewrite_paragraphs(s[165], ["GLM"])
    rewrite_paragraphs(s[167], ["Moonshot"])
    rewrite_paragraphs(s[171], ["GPT"])
    rewrite_paragraphs(s[173], ["DeepSeek"])
    apply_logo(slide, s[250], logos["zhipu-color.png"], 240000)
    s[166].width += 50000  # room for the longer label
    s[167].left = 4985000
    s[252].left -= 60000
    apply_logo(slide, s[252], logos["moonshot.png"], 200000)
    for box_id in (164, 166, 170, 172):
        changed.append(compute_absolute_box(s[box_id], [s[161]]))
    rewrite_paragraphs(s[179], ["R1: Independent Rating"])
    rewrite_paragraphs(s[181], ["R2: Shared Reasoning & Cross-check"])
    rewrite_paragraphs(s[183], ["Consul: Drop Unsupported Extremes"])
    s[180].left, s[180].width = 4650000, 550000
    s[182].left, s[182].width = 8090000, 500000
    apply_box(s[179], 2689048, 4640000 - 2689048)
    apply_box(s[181], 5220000, 8130000 - 5220000)
    apply_box(s[183], 8600000, 11015414 - 8600000)
    rewrite_paragraphs(s[186], ["Confidence-weighted Aggregation"])
    apply_box(s[186], 2676987, 8141299 - 2676987)
    rewrite_paragraphs(s[212], ["18 Indicators + Confidence"])
    rewrite_paragraphs(s[295], ["8 LLM Models", "18 Indicators", "2 Rounds"])
    changed += [(723709, 3189707, 2506006, 5139147), (2676987, 4412775, 11015414, 5058256), (6397444, 5090662, 9000000, 5297866)]

    # Stage 3 and Stage 4: GCIRI naming and typographic fixes only
    rewrite_paragraphs(s[214], ["Stage 3:", "ANCHORED", "GCIRI INFERENCE"])
    apply_box(s[214], 723709, 1782297)
    rewrite_paragraphs(s[229], ["City GCIRI Score"])
    s[229].left = 6790000
    rewrite_paragraphs(s[306], ["CITY RESILIENCE REPORT"])
    apply_box(s[306], 7403464, 3611950)
    rewrite_paragraphs(s[308], ["GCIRI Score", "3 Sub-Indices"])
    rewrite_paragraphs(s[293], ["Intelligent Urban Resilience Architecture: Global GCIRI Assessment System"])
    changed += [(723709, 5296648, 2506006, 6024962), (6397444, 6007468, 7900000, 6253689), (7403464, 6261013, 11015414, 6800000)]

    deck.save(str(target))
    return changed


def apply_logo_updates(source: Path, target: Path, assets: Path) -> list[tuple[int, int, int, int]]:
    """Author request 2026-10-17: Claude logo for the Stage 1 orchestrating agent, Gemini logo at the Consul."""
    deck = Presentation(str(source))
    slide = deck.slides[0]
    s = find_shapes(slide)
    agent = s[121]  # Gemini picture with PowerPoint-only background-removal effects
    cx, cy = agent.left + agent.width // 2, agent.top + agent.height // 2
    apply_logo(slide, agent, assets / "claude-color.png", 380000)
    s[182].width = 330000  # shorter R2 -> Consul arrow leaves room for the Consul logo
    width = 180000
    height = round(width * 260 / 248)  # aspect of the author's Gemini image
    row_top, row_height = 4412775, 205175
    slide.shapes.add_picture(str(assets / "gemini-author.png"), 8440000, row_top + (row_height - height) // 2, width, height)
    apply_box(s[183], 8640000, 11015414 - 8640000)
    deck.save(str(target))
    return [(cx - 230000, cy - 230000, cx + 230000, cy + 230000), (8420000, row_top, 11015414, row_top + row_height)]


def apply_powerpoint_line_breaks(shape) -> None:
    """Unwrap boxes whose longest paragraph overruns the wrap width by at most 3%.

    PowerPoint keeps such a paragraph on one line (the author's City Factor Evaluator text),
    whereas LibreOffice breaks it and pushes the last line out of the box.
    """
    frame = shape.text_frame
    widths = []
    for paragraph in frame.paragraphs:
        runs = [run for run in paragraph.runs if run.text]
        if not runs:
            continue
        if runs[0].font.size is None or runs[0].font.name not in (None, "Times New Roman"):
            return
        font = ImageFont.truetype(find_font_file(bool(runs[0].font.bold)), 1000)
        widths.append(sum(font.getlength(run.text) for run in runs) * runs[0].font.size.pt / 1000)
    left = frame.margin_left if frame.margin_left is not None else 91440
    right = frame.margin_right if frame.margin_right is not None else 91440
    available = (shape.width - left - right) / 12700
    if widths and available < max(widths) <= available * 1.03:
        frame.word_wrap = False


def find_font_file(bold: bool) -> str:
    query = "Times New Roman:bold" if bold else "Times New Roman"
    return subprocess.run(["fc-match", "-f", "%{file}", query], capture_output=True, text=True, check=True).stdout


def render_figure(pptx: Path, out_png: Path, out_pdf: Path | None = None) -> None:
    """Render the slide as PowerPoint shows it, crop to the figure area, write vector PDF and PNG.

    PowerPoint draws text boxes at their stored size until the text is edited, whereas LibreOffice
    re-grows auto-fit boxes around their centre, shifting overflowing labels. Auto-fit is therefore
    switched off in a temporary copy before the LibreOffice export.
    """
    with tempfile.TemporaryDirectory() as tmp:
        deck = Presentation(str(pptx))

        def walk(shapes):
            for shape in shapes:
                if shape.shape_type == 6:
                    walk(shape.shapes)
                elif shape.has_text_frame:
                    shape.text_frame.auto_size = MSO_AUTO_SIZE.NONE
                    if shape.text_frame.word_wrap is not False:
                        apply_powerpoint_line_breaks(shape)
        walk(deck.slides[0].shapes)
        stored = Path(tmp) / "stored_geometry.pptx"
        deck.save(str(stored))
        subprocess.run(["soffice", f"-env:UserInstallation=file://{Path(tmp) / 'profile'}", "--headless", "--convert-to",
                        "pdf", "--outdir", tmp, str(stored)], check=True, capture_output=True, timeout=180)
        page = PdfReader(str(Path(tmp) / "stored_geometry.pdf")).pages[0]
        height, k = float(page.mediabox.height), 72 / EMU_PER_INCH
        box = RectangleObject([CROP[0] * k, height - CROP[3] * k, CROP[2] * k, height - CROP[1] * k])
        page.mediabox = page.cropbox = box
        writer = PdfWriter()
        writer.add_page(page)
        cropped = Path(tmp) / "cropped.pdf"
        writer.write(str(cropped))
        subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-singlefile", str(cropped), str(Path(tmp) / "page")],
                       check=True, timeout=180)
        Image.open(Path(tmp) / "page.png").convert("RGB").save(out_png, dpi=(DPI, DPI))
        if out_pdf:
            cropped.replace(out_pdf)


def render_comparison(before: Path, after: Path, changed: list, out_png: Path) -> None:
    """Stack before/after renders; outline changed regions on the corrected version."""
    top, bottom = Image.open(before), Image.open(after).copy()
    draw = ImageDraw.Draw(bottom)
    to_px = lambda v, origin: round((v - origin) / EMU_PER_INCH * DPI)  # noqa: E731
    for left, upper, right, lower in changed:
        draw.rectangle([to_px(left, CROP[0]) - 6, to_px(upper, CROP[1]) - 6, to_px(right, CROP[0]) + 6,
                        to_px(lower, CROP[1]) + 6], outline=(220, 0, 0), width=7)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
    band = 110
    sheet = Image.new("RGB", (top.width, top.height + bottom.height + 2 * band + 40), "white")
    label = ImageDraw.Draw(sheet)
    label.text((30, 20), "Before (author slide, 2026-08-13)", fill="black", font=font)
    sheet.paste(top, (0, band))
    label.text((30, band + top.height + 40 + 20), "After (corrected 2026-10-17; red boxes = changed)", fill=(200, 0, 0), font=font)
    sheet.paste(bottom, (0, 2 * band + top.height + 40))
    sheet.save(out_png)
    preview = sheet.copy()
    preview.thumbnail((1800, 4000))
    preview.save(out_png.with_name(out_png.stem + "_preview.png"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--render", type=Path, help="render this (author-edited) slide instead of writing a corrected copy")
    parser.add_argument("--update-logos", action="store_true", help="with --render: Claude at Stage 1, Gemini at the Consul")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    corrected = out / "fig1_method_architecture_corrected.pptx"
    changed = apply_corrections(SOURCE, corrected, load_logos(out / "assets"))
    after = args.render.resolve() if args.render else corrected
    if args.render:
        corrected.unlink()
    if args.update_logos:
        updated = out / "fig1_method_architecture_claude_consul.pptx"
        changed += apply_logo_updates(after, updated, out / "assets")
        after = updated
    render_figure(SOURCE, out / "fig1_render_before.png")
    render_figure(after, out / f"{after.stem}.png", out / f"{after.stem}.pdf")
    render_comparison(out / "fig1_render_before.png", out / f"{after.stem}.png", changed, out / "fig1_before_after.png")
    print(out)


if __name__ == "__main__":
    main()


def apply_epoch27_corrections(pptx: Path) -> dict:
    """Align the existing author slide with v29; preserve original geometry/style."""
    from pptx.util import Pt
    deck = Presentation(str(pptx))
    shapes = find_shapes(deck.slides[0])
    replacements = {
        42: ['Stage 1 (50-City Audit):', 'RETRIEVAL-', 'AUGMENTED', 'CITY PROFILING'],
        115: ['50-City Audit Context (Off in 5,862-City Baseline)'],
        220: ['Absorptive, Response', '& Restorative Capacities'],
        222: ['Local Hazard & Moncho: R_T = R_c × (1+F)'],
        294: ['Parameter-Free 250/9 Normalization'],
        227: ['GIRI Trapezoid Integration (A/P ÷ 250/9)'],
    }
    changes = {}
    for sid, lines in replacements.items():
        shape = shapes[sid]; changes[str(sid)] = {'before':shape.text, 'after':'\n'.join(lines)}
        frame = shape.text_frame
        # Preserve first paragraph styling while supplying explicit line breaks.
        first = frame.paragraphs[0]
        run = first.runs[0]
        run.text = '\n'.join(lines)
        for other in list(first.runs)[1:]: other._r.getparent().remove(other._r)
        for paragraph in list(frame.paragraphs)[1:]: paragraph._p.getparent().remove(paragraph._p)
        frame.word_wrap = False; frame.auto_size = MSO_AUTO_SIZE.NONE
        if sid == 115:
            shape.width = 4000000
        if sid in [115,222,227,294]:
            run.font.size = Pt({115:8.5,222:9.0,227:9.0,294:9.0}[sid])
    deck.save(str(pptx))
    return changes
