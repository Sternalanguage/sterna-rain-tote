"""Run with python -B scripts/check.py. No packages or saved test files needed."""

import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
GROUPS = ("rain-walk", "letter-H", "letter-E", "letter-L1", "letter-L2", "letter-O")
HREF = "{http://www.w3.org/1999/xlink}href"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_art(folder, expected=None):
    spec = json.loads((folder / "spec.json").read_text(encoding="utf-8"))
    color = spec.get("label_color", "red")
    if expected:
        require(color == expected, f"{folder}: unexpected variant")
    filename, ground = {"yellow": ("eyes-yellow.png", "#FFE48B"),
                        "red": ("eyes.png", "#F3111F")}[color]
    require(spec.get("label_srgb", "#F3111F") == ground, f"{folder}: wrong ground")
    raw = (HERE.parent / "assets" / filename).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == spec["logo_sha256"], f"{folder}: artwork hash")
    eyes = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
    for name, copies in (("preview", 1), ("print", 0), ("label", 2)):
        path = folder / (name + ".svg")
        root = ET.parse(path).getroot()
        ids = [g.get("id", "") for g in root.iterfind(".//{*}g")]
        if name != "label":
            for group in GROUPS:
                require(ids.count(group) == 1, f"{path}: expected one group {group}")
        if name != "preview":
            size = [root.get(key, "") for key in ("width", "height")]
            require(all(v.endswith("mm") and float(v[:-2]) > 0 for v in size),
                    f"{path}: expected dimensions in mm")
            if name == "label":
                require([float(v[:-2]) for v in size] == [62, 26], f"{path}: label size")
            else:
                require(not any("handle" in i.lower() for i in ids), f"{path}: handles")
        images = root.findall(".//{*}image")
        require(len(images) == copies, f"{path}: expected {copies} eye images")
        if copies:
            require(any(r.get("fill") == ground for r in root.iterfind(".//{*}rect")),
                    f"{path}: wrong woven background")
        for image in images:
            require(image.get(HREF) == eyes, f"{path}: exact {filename} required")
    require(isinstance(spec, dict) and spec, f"{folder}: missing spec data")
    front = ET.parse(folder / "print.svg").getroot()
    dims = [float(front.get(k)[:-2]) for k in ("width", "height")]
    require(all(abs(a-b) < .00001 for a, b in zip(dims, spec["panel_box"])),
            f"{folder}: inconsistent panel dimensions")
    require(spec["label_flat"] == [62, 26], f"{folder}: inconsistent label dimensions")


def main():
    if len(sys.argv) > 1:
        for folder in sys.argv[1:]:
            check_art(Path(folder))
            print(f"PASS {folder}")
        return
    cases = (
        ("default 330x380", ""),
        ("sunshine", "--label yellow"),
        ("rounded", "--width 410 --height 300 --corner round --cut 35"),
        ("tapered", "--width 420 --height 310 --bottom-width 300 --corner square --label yellow"),
        ("invalid", "--width -2"),
    )
    for name, flags in cases:
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "output"
            cmd = [sys.executable, "-B", str(HERE / "render.py"), "--out", str(folder)]
            result = subprocess.run(cmd + flags.split(), capture_output=True)
            if name == "invalid":
                require(result.returncode != 0, "Negative width accepted")
            else:
                require(result.returncode == 0, result.stderr.decode(errors="replace"))
                check_art(folder, "yellow" if "--label yellow" in flags else "red")
                if name == "default 330x380":
                    original = (folder / "print.svg").read_bytes()
                if name == "sunshine":
                    require(original == (folder / "print.svg").read_bytes(), "Bag print changed")
            print(f"PASS {name}")


if __name__ == "__main__":
    main()
