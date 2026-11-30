#!/usr/bin/env python3
"""
Erzeugt aus dem AutoCAD-Grundriss (PDF) die Daten für den Spindplan im Programm:

    plan.webp        Ausschnitt des Gebäudes (ohne Plankopf), hell/grau
    spindplan.json   Position und Größe jedes Spind-Kästchens in PDF-Punkten

Aufruf:
    python3 plan_aus_pdf.py /pfad/zum/GrundrissSpinde.pdf
    python3 build.py

Benötigt: poppler-utils (pdftotext, pdftoppm) und Pillow.
Die Spindnummern werden aus dem Text der PDF gelesen (Schrifthöhe ~9,2 pt).
Jeder Spind ist ein Kästchen mit der Nummer oben links; die Ausrichtung
(Reihe oder Spalte) ergibt sich aus der Lage der Nachbarnummern n-1 / n+1.
"""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HIER = Path(__file__).resolve().parent
# Ausschnitt in PDF-Punkten (Querformat nach Drehung): Gebäude ohne Plankopf rechts unten
X0, Y0, X1, Y1 = 225, 505, 2815, 2260
DPI = 130
SCHRIFTHOEHE = 9.16      # Höhe der Spindnummern im Plan
TIEFE = 27.5             # Tiefe eines Spind-Kästchens (quer zur Reihe)


def main(pdf: Path):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run(["pdftotext", "-bbox", str(pdf), str(tmp / "w.html")], check=True, capture_output=True)
        woerter = [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>',
            (tmp / "w.html").read_text(encoding="utf-8"))]

        def nachbarn(x):
            return [v[4] for v in woerter if v is not x and abs(v[1] - x[1]) < 1.5
                    and (0 <= v[0] - x[2] < 12 or 0 <= x[0] - v[2] < 12)]

        # Spindnummern: Zahlen in Spind-Schrifthöhe im Ausschnitt, nicht Teil eines Raumnamens („Umkleide 40 P“)
        pos = {}
        for x in woerter:
            if (re.fullmatch(r"\d{1,3}", x[4]) and abs((x[3] - x[1]) - SCHRIFTHOEHE) < 0.2
                    and X0 < x[0] < X1 and Y0 < x[1] < Y1
                    and all(re.fullmatch(r"\d{1,3}", n) for n in nachbarn(x))):
                pos[int(x[4])] = x

        zellen = {}
        for n, x in pos.items():
            best = None
            for m in (n - 1, n + 1):
                if m in pos:
                    dx, dy = pos[m][0] - x[0], pos[m][1] - x[1]
                    d = math.hypot(dx, dy)
                    if d < 35 and (best is None or d < best[0]):
                        best = (d, dx, dy)
            if best and abs(best[1]) > abs(best[2]):
                cw, ch = abs(best[1]), TIEFE
            elif best:
                cw, ch = TIEFE, abs(best[2])
            else:
                cw, ch = 22.5, 22.5
            zellen[n] = [round(x[0] - 2, 1), round(x[1] - 3, 1), round(cw, 1), round(ch, 1)]

        # Hintergrundbild: grau, aufgehellt, damit farbige Markierungen hervorstechen
        s = DPI / 72
        subprocess.run(["pdftoppm", "-r", str(DPI), "-x", str(round(X0 * s)), "-y", str(round(Y0 * s)),
                        "-W", str(round((X1 - X0) * s)), "-H", str(round((Y1 - Y0) * s)), "-gray", "-png",
                        str(pdf), str(tmp / "bild")], check=True, capture_output=True)
        bild = Image.open(next(tmp.glob("bild*.png"))).convert("L")
        bild = bild.point(lambda v: 255 - int((255 - v) * 0.75))
        bild.save(HIER / "plan.webp", format="WEBP", lossless=True, method=6)

    daten = {"x": X0, "y": Y0, "w": X1 - X0, "h": Y1 - Y0, "zellen": {str(k): zellen[k] for k in sorted(zellen)}}
    (HIER / "spindplan.json").write_text(json.dumps(daten, separators=(",", ":")), encoding="utf-8")
    print(f"{len(zellen)} Spinde erkannt ({min(zellen)}–{max(zellen)}), "
          f"plan.webp {(HIER / 'plan.webp').stat().st_size // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Aufruf: python3 plan_aus_pdf.py GrundrissSpinde.pdf")
    main(Path(sys.argv[1]))
