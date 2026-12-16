#!/usr/bin/env python3
"""Fit the Sterna rain artwork to a finished bag panel, in millimetres."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from lettering import lettering

ASSETS = Path(__file__).resolve().parents[1] / "assets"
EYES_SHA = "37a2e3054387df3c76a7417cbfd199b963ac7f2b81a2957dca46a6f5a75e54e2"
CANVAS = "#F8F4EA"
# Both variants use the same 300 × 174 art. The SVG colour master embeds the
# original. Use its lossless PNG export for editors without SVG filter support.
LABELS = {
    "red": ("#F3111F", "eyes.png", EYES_SHA),
    "yellow": ("#FFE48B", "eyes-yellow.png",
               "3cef4df5f56500e0c7e0992714ab852b7a13fe61ac11eb54a6f51de1a9796cde"),
}


def n(x):
    return f"{x:.5f}".rstrip("0").rstrip(".") or "0"


def pt(x, y):
    return f"{n(x)} {n(y)}"


def svg(width, height, title, body, x=0, y=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{n(width)}mm" height="{n(height)}mm" '
            f'viewBox="{pt(x,y)} {pt(width,height)}">\n'
            f'<title>{title}</title>\n{body}\n</svg>\n')


def label(art, ground, unfolded=False):
    # Never stretch, crop, mirror or trace the incoming 300 x 174 logo.
    width, offsets = (62, (6, 31)) if unfolded else (25, (0,))
    elements = [f'<rect width="{width}" height="26" fill="{ground}"/>']
    for x in offsets:
        elements.append(f'<image x="{x}" y="5.75" width="25" height="14.5" '
                        f'preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{art}"/>')
    return "\n".join(elements)


def panel(args):
    """Return a trim path, y/left/right profile, and actual corner size."""
    if args.profile:
        if any(x is not None for x in (args.width, args.height, args.cut, args.bottom_width, args.corner)):
            raise ValueError("Use --profile alone for the outline. Omit width, height, bottom-width, corner and cut.")
        rows = json.loads(args.profile.read_text(encoding="utf-8-sig"))
        if not isinstance(rows, list) or not 2 <= len(rows) <= 500:
            raise ValueError("Use 2–500 [y, left-x, right-x] rows.")
        for i, row in enumerate(rows):
            if (not isinstance(row, list) or len(row) != 3 or
                    not all(type(x) in (int, float) and math.isfinite(x) and 0 <= x <= 3000 for x in row)
                    or row[2] <= row[1] or (i and row[0] <= rows[i-1][0])):
                raise ValueError("Expected strictly ascending [y, left-x, right-x] rows in mm.")
        if rows[0][0] != 0 or min(r[1] for r in rows) != 0:
            raise ValueError("The panel bounding box must start at x=0, y=0.")
        coords = [pt(r,y) for y,l,r in rows] + [pt(l,y) for y,l,r in reversed(rows)]
        return "M" + " L".join(coords) + " Z", rows, 0

    w = args.width if args.width is not None else 330
    h = args.height if args.height is not None else 380
    b = args.bottom_width if args.bottom_width is not None else w
    if min(w, h, b) <= 0 or max(w, h, b) > 3000:
        raise ValueError("Use positive dimensions up to 3000 mm.")
    corner = args.corner or ("bevel" if args.depth or args.cut else "square")
    c = args.cut if args.cut is not None else (0 if corner == "square" else args.depth/2)
    if corner == "round" and args.cut is None:
        c = min(w,b,h) * .10
    if (corner == "square" and c) or (corner != "square" and c <= 0) or 2*c >= min(w,b,h):
        raise ValueError("For bevel or round, set --cut below half the narrowest dimension. Square takes no cut.")
    x1 = max(0, (b-w)/2)
    x2 = max(0, (w-b)/2)
    rows = [[0, x1, x1+w], [h-c, x2, x2+b]]
    path = f"M{pt(x1,0)} L{pt(x1+w,0)} L{pt(x2+b,h-c)} "
    if c:
        rows.append([h, x2+c, x2+b-c])
        if corner == "round":
            path += f"A{n(c)} {n(c)} 0 0 1 {pt(x2+b-c,h)} H{n(x2+c)} A{n(c)} {n(c)} 0 0 1 {pt(x2,h-c)} "
        else:
            path += f"L{pt(x2+b-c,h)} H{n(x2+c)} "
    return path + f"L{pt(x2,h-c)} Z", rows, c


def edge(rows, y, side=2):
    for (y0,*a), (y1,*b) in zip(rows, rows[1:]):
        if y0 <= y <= y1:
            m = (b[side-1] - a[side-1]) / (y1 - y0)
            return a[side-1]+m*(y-y0), m
    raise ValueError("An anchor is outside the bag.")


def place(rows, y, before, after):
    """Rotate a vertical edge to the actual local seam tangent."""
    x, slope = edge(rows, y)
    if abs(slope) > .6:
        raise ValueError("Seam too steep. Move --bird-y or --tag-top onto a straighter seam.")
    for dy in (-before, after):
        if abs(edge(rows, y+dy)[0] - (x+slope*dy)) > .35:
            raise ValueError("A seam bend crosses the feet or label. Move --bird-y or --tag-top.")
    angle = -math.degrees(math.atan(slope))
    return f'translate({pt(x,y)}) rotate({n(angle)})', [round(x,3), round(y,3), round(angle,3) or 0]


def handles(rows, drop, strap):
    _,left,right = rows[0]
    center = (left+right)/2
    spacing = (right-left)*.42
    a,b = center-spacing/2,center+spacing/2
    # Two parallel stitches on the near handle. Preview only.
    result = ['<g id="handles" fill="none">']
    for offset, weight, color in [(0,strap+1,"#C6BAA6"),(0,strap,CANVAS),
                                  (-strap/2+2,.32,"#D9CFBE"),(strap/2-2,.32,"#D9CFBE")]:
        top = -drop+strap/2-offset
        d = (f'M{pt(a-offset,3)} C{pt(a-offset,top*.61)} {pt(center-spacing*.33,top)} {pt(center,top)} '
             f'C{pt(center+spacing*.33,top)} {pt(b+offset,top*.61)} {pt(b+offset,3)}')
        result.append(f'<path stroke="{color}" stroke-width="{n(weight)}" d="{d}"/>')
    result.append('</g>')
    return "\n".join(result)


def render(args):
    base = all(v is None for v in (args.width,args.height,args.bottom_width,args.profile,args.corner,args.cut))
    if args.depth is None:
        args.depth = 100 if base else 0
    if args.depth < 0:
        raise ValueError("Depth cannot be negative.")
    path, rows, cut = panel(args)
    w,h = max(r[2] for r in rows),rows[-1][0]
    opening = rows[0][2]-rows[0][1]
    if min(w,h,opening) < 120 or not .42 <= w/h <= 2.3:
        raise ValueError("For mini or extreme formats, use the manual adaptation steps in SKILL.md.")
    if args.depth >= min(opening,h):
        raise ValueError("Depth must be smaller than opening and height.")
    hem = min(30,.095*h) if args.hem is None else args.hem
    drop = min(215,.8*h) if args.drop is None else args.drop
    strap = min(22,.085*opening) if args.strap is None else args.strap
    if not 0 < hem < .22*h or not 6 <= strap < opening*.25 or not strap < drop <= 1500:
        raise ValueError("Check hem, handle drop and strap width in mm.")
    tag_y = hem if args.tag_top is None else args.tag_top
    bird_y = h*.29 if args.bird_y is None else args.bird_y
    scale = min(w/567, h/636)
    if not 0 < args.bird_scale <= 1.35:
        raise ValueError("Choose --bird-scale above 0 and at most 1.35.")
    scale *= args.bird_scale
    # Protect the top stitch even when the whole group rotates with a tapered seam.
    if args.bird_y is None:
        for _ in range(3):
            slope = edge(rows, bird_y)[1]
            rise = scale * (108 + 202 * max(0, -slope)) / math.hypot(1, slope)
            bird_y = max(bird_y, hem + rise + min(5, .02*h), tag_y + 28 + scale*23)
    if not (0 <= tag_y and tag_y+26+scale*23 < bird_y < h*.51):
        raise ValueError("Adjust --tag-top and --bird-y to separate the label and feet.")
    tag_tf, tag_pos = place(rows,tag_y,0,26)
    bird_tf, bird_pos = place(rows,bird_y,20*scale,23*scale)
    # Coordinates in rain.svg: the midpoint of the two feet is (210,108).
    slope = edge(rows,bird_y)[1]
    factor = scale / math.hypot(1, slope)
    top = bird_y - factor*(108+202*max(0,-slope))
    low = bird_y + factor*(101+202*max(0,slope))
    if top < hem or low > h*.55:
        raise ValueError("Rain artwork outside the reserved space. Reduce --bird-scale or move --bird-y.")
    mascot = (ASSETS/"rain.svg").read_text(encoding="utf-8")
    mascot = mascot[mascot.index('<g id="rain-walk"'):mascot.rindex('</svg>')].strip()
    ground, artwork, expected = LABELS[args.label]
    eye_bytes = (ASSETS/artwork).read_bytes()
    if hashlib.sha256(eye_bytes).hexdigest() != expected:
        raise ValueError(f"Restore {artwork} from the skill bundle.")
    eyes = base64.b64encode(eye_bytes).decode("ascii")
    # Fit the letters to the lower portion, independent of the sloping top.
    left = edge(rows,.78*h,1)[0]
    right = edge(rows,.78*h)[0]
    if right-left < w*.59:
        raise ValueError("Narrow lower face. Use manual lettering placement.")
    letters = lettering(right-left,h)
    defs = f'<defs><clipPath id="panel"><path d="{path}"/></clipPath></defs>'
    art = (f'<g id="front-art" clip-path="url(#panel)">\n'
           f'<g id="HELLO" transform="translate({n(left)} 0)">\n{letters}\n</g>\n'
           f'<g id="edge-anchor" transform="{bird_tf} scale({scale:.9f}) translate(-210 -108)">\n'
           f'{mascot}\n</g>\n</g>')
    body = (defs+"\n"+handles(rows,drop,strap)+"\n"
            f'<path id="canvas" d="{path}" fill="{CANVAS}" stroke="#C8BBA7" stroke-width=".6"/>\n'
            f'<path id="hem" d="M{pt(edge(rows,hem,1)[0],hem)} H{n(edge(rows,hem)[0])}" '
            f'fill="none" stroke="#B8AB98" stroke-width=".45" stroke-dasharray="2 1.6"/>\n'
            f'{art}\n<g id="woven-label" transform="{tag_tf}">{label(eyes,ground)}</g>')
    notes = ["Finished front only. No panel seam allowance, bleed or back print.",
             "Test edge-to-edge printing, folds and usable print area with the maker.",
             "RGB preview. Match physical ink and thread samples before production."]
    if args.profile or opening != rows[1][2]-rows[1][1] or args.bird_scale > 1 or args.bird_y is not None:
        notes.append("Inspect the two feet, rain clearance, letter gaps and corner crops on this custom shape.")
    spec = dict(units="mm", panel_box=[w,h], opening=opening, depth=args.depth,
                corner="profile" if args.profile else args.corner or ("bevel" if cut else "square"),
                corner_size=cut, panel_path=path, hem=hem, handle_drop=drop,
                strap_width=strap, handle_centers=round(.42*opening,3),
                anchor_order=["x_mm","y_mm","rotation_deg"], feet=bird_pos,
                rain_scale=round(scale,8), tag_top=tag_pos, label_visible=[25,26],
                label_flat=[62,26], label_fold_x=31, label_stitch_x=[6,56],
                logo_size=[25,14.5], logo_sha256=expected, notes=notes)
    spec.update(label_color=args.label, label_srgb=ground, label_asset=artwork)
    outputs = {
        "preview.svg": svg(w+57,h+drop+32,"Sterna · Assembly preview",body,-16,-drop-16),
        "print.svg": svg(w,h,"Sterna · Front artwork at trim size",defs+"\n"+art),
        "label.svg": svg(62,26,"Sterna · Two faces before centre fold",label(eyes,ground,True)),
        "spec.json": json.dumps(spec, ensure_ascii=False, indent=2)+"\n",
    }
    args.out.mkdir(parents=True,exist_ok=True)
    if any((args.out/key).exists() for key in outputs):
        raise ValueError("Output already exists. Choose a new --out folder.")
    for key,data in outputs.items():
        (args.out/key).write_bytes(data.encode("utf-8"))
    print(f"{n(w)} x {n(h)} mm  |  "+", ".join(outputs))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for option, help_text in [
        ("width","width at opening"),("height","visible front height"),("depth","bottom depth"),
        ("bottom-width","width above bottom corners"),("cut","bevel run or corner radius"),
        ("drop","handle rise above opening"),("strap","strap width"),("hem","top hem height"),
        ("tag-top","y at top of side label"),("bird-y","y at midpoint of feet")]:
        p.add_argument("--"+option,type=float,help=help_text+" (mm)")
    p.add_argument("--bird-scale",type=float,default=1,help="uniform motif multiplier")
    p.add_argument("--corner",choices=["square","round","bevel"])
    p.add_argument("--label", choices=list(LABELS), default="red",
                   help="woven ground only: red (original) or yellow (Sunshine Yellow)")
    p.add_argument("--profile",type=Path,help="custom panel JSON with [y, left, right] rows in mm")
    p.add_argument("--out",type=Path,required=True,help="new output directory")
    args = p.parse_args()
    if any(isinstance(v,float) and not math.isfinite(v) for v in vars(args).values()):
        p.error("Use finite dimensions.")
    try:
        render(args)
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
