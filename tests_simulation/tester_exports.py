# -*- coding: utf-8 -*-
"""
Test 5 : exports Excel, PDF, Word, PowerPoint et image.

Chaque export est écrit dans un dossier temporaire puis contrôlé (existence,
taille, réouverture quand le format le permet).
"""

from __future__ import annotations

import tempfile
import traceback
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import pandas as pd

from harnais import CompteurResultats, lire_csv_simulation


def _dossier() -> Path:
    dossier = Path(tempfile.gettempdir()) / "ana_stat_tests_exports"
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier


def tester_excel(compteur: CompteurResultats, donnees) -> None:
    from Export.export_avance import exporter_excel

    chemin = _dossier() / "export_test.xlsx"
    try:
        exporter_excel(donnees.head(20), str(chemin))
        if not chemin.exists() or chemin.stat().st_size < 1000:
            compteur.echec("Export Excel : fichier absent ou trop petit")
            return
        compteur.ok(f"Export Excel : {chemin.stat().st_size} octets")
        relu = pd.read_excel(chemin)
        if relu.shape == donnees.head(20).shape:
            compteur.ok(f"Export Excel : relecture conforme ({relu.shape[0]} x {relu.shape[1]})")
        else:
            compteur.echec("Export Excel : dimensions relues différentes", f"{relu.shape}")
    except Exception:
        compteur.echec("Export Excel : exception", traceback.format_exc())


def tester_pdf(compteur: CompteurResultats, donnees) -> None:
    from Export.export_avance import exporter_pdf

    chemin = _dossier() / "export_test.pdf"
    try:
        exporter_pdf(donnees.head(12), "Test ANA-STAT", str(chemin))
        if not chemin.exists() or chemin.stat().st_size < 1000:
            compteur.echec("Export PDF : fichier absent ou trop petit")
            return
        contenu = chemin.read_bytes()[:5]
        if contenu == b"%PDF-":
            compteur.ok(f"Export PDF : {chemin.stat().st_size} octets, en-tête valide")
        else:
            compteur.echec("Export PDF : en-tête invalide", str(contenu))
    except Exception:
        compteur.echec("Export PDF : exception", traceback.format_exc())


def tester_word(compteur: CompteurResultats, donnees) -> None:
    from Export.export_avance import exporter_word

    chemin = _dossier() / "export_test.docx"
    try:
        exporter_word(donnees.head(12), "Test ANA-STAT", str(chemin))
        if not chemin.exists() or chemin.stat().st_size < 1000:
            compteur.echec("Export Word : fichier absent ou trop petit")
            return
        compteur.ok(f"Export Word : {chemin.stat().st_size} octets")
        from docx import Document

        document = Document(str(chemin))
        if any("Test ANA-STAT" in p.text for p in document.paragraphs):
            compteur.ok("Export Word : titre retrouvé")
        else:
            compteur.echec("Export Word : titre absent du document")
        if document.tables:
            compteur.ok("Export Word : tableau présent")
        else:
            compteur.echec("Export Word : tableau absent")
    except Exception:
        compteur.echec("Export Word : exception", traceback.format_exc())


def tester_powerpoint(compteur: CompteurResultats, donnees) -> None:
    from Export.export_avance import exporter_powerpoint
    from matplotlib.figure import Figure

    dossier = _dossier()
    image = dossier / "graphique_pptx.png"
    try:
        figure = Figure(figsize=(6, 4))
        ax = figure.add_subplot(111)
        ax.bar(["A", "B", "C"], [3, 7, 5])
        ax.set_title("Graphique de test")
        figure.tight_layout()
        figure.savefig(image, dpi=100)

        chemin = dossier / "export_test.pptx"
        exporter_powerpoint(donnees.head(8), "Test ANA-STAT", str(chemin), str(image))
        if not chemin.exists() or chemin.stat().st_size < 5000:
            compteur.echec("Export PowerPoint : fichier absent ou trop petit")
            return
        compteur.ok(f"Export PowerPoint : {chemin.stat().st_size} octets")
        from pptx import Presentation

        presentation = Presentation(str(chemin))
        if len(presentation.slides) >= 1:
            compteur.ok(f"Export PowerPoint : {len(presentation.slides)} diapositive(s)")
        else:
            compteur.echec("Export PowerPoint : aucune diapositive")
    except Exception:
        compteur.echec("Export PowerPoint : exception", traceback.format_exc())


def tester_image(compteur: CompteurResultats) -> None:
    from Export.export_avance import exporter_image
    from matplotlib.figure import Figure

    chemin = _dossier() / "export_test.png"
    try:
        figure = Figure(figsize=(6, 4))
        ax = figure.add_subplot(111)
        ax.plot([1, 2, 3], [2, 5, 3])
        ax.set_title("Image de test")
        figure.tight_layout()
        exporter_image(figure, str(chemin))
        if not chemin.exists() or chemin.stat().st_size < 1000:
            compteur.echec("Export image : fichier absent ou trop petit")
            return
        if chemin.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n":
            compteur.ok(f"Export image : PNG valide ({chemin.stat().st_size} octets)")
        else:
            compteur.echec("Export image : en-tête PNG invalide")
    except Exception:
        compteur.echec("Export image : exception", traceback.format_exc())


def main() -> None:
    compteur = CompteurResultats("TEST 5 — Exports")
    donnees = lire_csv_simulation("Demographie_regions.csv")
    tester_excel(compteur, donnees)
    tester_pdf(compteur, donnees)
    tester_word(compteur, donnees)
    tester_powerpoint(compteur, donnees)
    tester_image(compteur)
    compteur.finaliser("05_exports.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
