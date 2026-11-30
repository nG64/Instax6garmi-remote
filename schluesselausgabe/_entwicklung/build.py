#!/usr/bin/env python3
"""
Baut ../Schluesselausgabe.html aus vorlage.html: Bibliotheken und Schrift werden
eingebettet (inkl. ../logo.png), damit die Datei ohne Internet und ohne Installation läuft.

Benötigt: npm (für den Download der Bibliotheken) und die Schrift Liberation Sans
(Linux: Paket fonts-liberation; oder Pfade unten anpassen).

    python3 build.py
"""
import base64
import subprocess
import tarfile
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
ZIEL = HIER.parent / "Schluesselausgabe.html"
PAKETE = {
    "__XLSX__": ("xlsx@0.18.5", "package/dist/xlsx.full.min.js"),
    "__JSPDF__": ("jspdf@2.5.2", "package/dist/jspdf.umd.min.js"),
    "__JSZIP__": ("jszip@3.10.1", "package/dist/jszip.min.js"),
}
SCHRIFTEN = {
    "__FONT_REGULAR__": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "__FONT_BOLD__": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
}


def main():
    html = (HIER / "vorlage.html").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        for platzhalter, (paket, pfad) in PAKETE.items():
            tgz = subprocess.run(["npm", "pack", paket, "--silent"], cwd=tmp, check=True,
                                 capture_output=True, text=True).stdout.strip().splitlines()[-1]
            with tarfile.open(Path(tmp) / tgz) as t:
                js = t.extractfile(pfad).read().decode("utf-8")
            assert "</script" not in js.lower()
            html = html.replace(f"/*{platzhalter}*/", js, 1)
    for platzhalter, pfad in SCHRIFTEN.items():
        html = html.replace(f"/*{platzhalter}*/", base64.b64encode(Path(pfad).read_bytes()).decode(), 1)
    logo = HIER.parent / "logo.png"
    from struct import unpack
    breite, hoehe = unpack(">II", logo.read_bytes()[16:24])
    html = html.replace("/*__LOGO__*/", base64.b64encode(logo.read_bytes()).decode(), 1)
    html = html.replace("/*__LOGO_RATIO__*/", f"{breite / hoehe:.4f}", 1)
    # Spindplan (aus plan_aus_pdf.py): Bild + Spindpositionen
    plan_json, plan_bild = HIER / "spindplan.json", HIER / "plan.webp"
    if plan_json.exists() and plan_bild.exists():
        import json
        daten = json.loads(plan_json.read_text(encoding="utf-8"))
        daten["bild"] = "data:image/webp;base64," + base64.b64encode(plan_bild.read_bytes()).decode()
        html = html.replace("/*__SPINDPLAN__*/null", json.dumps(daten, separators=(",", ":")), 1)
    ZIEL.write_text(html, encoding="utf-8")
    print(f"Geschrieben: {ZIEL} ({ZIEL.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
