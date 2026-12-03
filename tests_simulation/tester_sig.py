# -*- coding: utf-8 -*-
"""
Test 8 : SIG / cartographie du Mali.

Vérifie le chargement des contours administratifs, le cadrage complet du
territoire (et non un fragment), l'appariement des 20 régions simulées, le
remplissage du tableau et le rafraîchissement automatique au premier affichage.
"""

from __future__ import annotations

import tempfile
import traceback
from pathlib import Path

from harnais import CompteurResultats, installer_application, lire_csv_simulation
from tester_pages import _neutraliser_boites

CONTOURS_ATTENDUS = {"Régions": 20, "Cercles": 160, "Communes": 701, "Mali": 1}


def tester_contours(compteur: CompteurResultats) -> None:
    from SIG.sig import charger_contours

    for niveau, attendu in CONTOURS_ATTENDUS.items():
        try:
            entites = charger_contours(niveau)
            if len(entites) == attendu:
                compteur.ok(f"SIG contours {niveau} : {attendu} entité(s)")
            else:
                compteur.echec(
                    f"SIG contours {niveau} : nombre inattendu",
                    f"attendu {attendu}, obtenu {len(entites)}",
                )
        except Exception:
            compteur.echec(f"SIG contours {niveau} : exception", traceback.format_exc())

    try:
        mali = charger_contours("Mali")
        if not mali:
            compteur.echec("SIG cadrage : contour du Mali absent")
            return
        xmin, ymin, xmax, ymax = mali[0]["bbox"]
        largeur, hauteur = xmax - xmin, ymax - ymin
        if largeur > 14 and hauteur > 13:
            compteur.ok(f"SIG cadrage Mali : {largeur:.1f}° x {hauteur:.1f}°, territoire complet")
        else:
            compteur.echec(
                "SIG cadrage Mali : étendue trop faible (fragment)",
                f"largeur={largeur:.1f}, hauteur={hauteur:.1f}",
            )
    except Exception:
        compteur.echec("SIG cadrage Mali : exception", traceback.format_exc())


def tester_page(compteur: CompteurResultats, donnees) -> None:
    from PyQt6.QtWidgets import QApplication, QPushButton

    from SIG.sig import creer_page_sig

    etat = {"donnees": None}
    page = None
    try:
        page = creer_page_sig(
            lambda: etat["donnees"],
            lambda: "Démographie",
            lambda *args, **kwargs: None,
        )
        page.resize(1200, 800)

        # Les données arrivent après la construction : le premier affichage
        # doit les prendre en compte sans clic sur « Actualiser ».
        etat["donnees"] = donnees
        page.show()
        QApplication.processEvents()

        if page.donnees is None or page.donnees.shape[0] != 20:
            compteur.echec(
                "SIG premier affichage : données non prises en compte",
                f"données={None if page.donnees is None else page.donnees.shape}",
            )
            return
        compteur.ok("SIG premier affichage : 20 lignes prises en compte automatiquement")

        if page.niveau_courant == "Régions":
            compteur.ok("SIG : niveau « Régions » détecté automatiquement")
        else:
            compteur.echec("SIG : niveau détecté incorrect", page.niveau_courant)

        if len(page.features) == 20:
            compteur.ok("SIG : 20 régions chargées sur la carte")
        else:
            compteur.echec("SIG : nombre de régions incorrect", str(len(page.features)))

        if page.combo_geo.currentText() == "Région":
            compteur.ok("SIG : colonne géographique « Région » détectée")
        else:
            compteur.echec(
                "SIG : colonne géographique incorrecte",
                page.combo_geo.currentText(),
            )

        if page.combo_valeur.currentText() != "Aucune (carte vide)":
            compteur.ok(f"SIG : variable choisie automatiquement ({page.combo_valeur.currentText()})")
        else:
            compteur.echec("SIG : aucune variable automatiquement choisie")

        if len(page.valeurs) == 20 and not page.inconnues:
            compteur.ok("SIG : 20 régions appariées, aucune inconnue")
        else:
            compteur.echec(
                "SIG : appariement incomplet",
                f"valeurs={len(page.valeurs)}, inconnues={page.inconnues[:5]}",
            )

        if page.tableau.rowCount() == 20:
            compteur.ok("SIG : tableau des 20 régions rempli")
        else:
            compteur.echec(
                "SIG : tableau incomplet",
                f"{page.tableau.rowCount()} ligne(s)",
            )

        if page._ax is not None:
            largeur = page._ax.get_xlim()[1] - page._ax.get_xlim()[0]
            hauteur = page._ax.get_ylim()[1] - page._ax.get_ylim()[0]
            if largeur > 14 and hauteur > 13:
                compteur.ok(f"SIG : carte cadrée sur tout le Mali ({largeur:.1f}° x {hauteur:.1f}°)")
            else:
                compteur.echec(
                    "SIG : carte recadrée sur un fragment",
                    f"largeur={largeur:.1f}, hauteur={hauteur:.1f}",
                )
        else:
            compteur.echec("SIG : axes de la carte absents")

        boutons = {b.text().strip(): b for b in page.findChildren(QPushButton)}
        if "Recentrer la carte" in boutons:
            compteur.ok("SIG : bouton « Recentrer la carte » présent")
            page._ax.set_xlim(-5.0, -4.0)
            page._ax.set_ylim(12.0, 13.0)
            boutons["Recentrer la carte"].click()
            QApplication.processEvents()
            largeur = page._ax.get_xlim()[1] - page._ax.get_xlim()[0]
            hauteur = page._ax.get_ylim()[1] - page._ax.get_ylim()[0]
            if largeur > 14 and hauteur > 13:
                compteur.ok("SIG : recentrage restaurant le territoire complet")
            else:
                compteur.echec(
                    "SIG : recentrage inefficace",
                    f"largeur={largeur:.1f}, hauteur={hauteur:.1f}",
                )
        else:
            compteur.echec("SIG : bouton « Recentrer la carte » absent")

        dossier = Path(tempfile.gettempdir()) / "ana_stat_tests_sig"
        dossier.mkdir(parents=True, exist_ok=True)
        chemin = dossier / "carte_test.png"
        page.figure.savefig(chemin, dpi=80)
        if chemin.exists() and chemin.stat().st_size > 10_000:
            compteur.ok(f"SIG : rendu PNG valide ({chemin.stat().st_size} octets)")
        else:
            compteur.echec(
                "SIG : rendu PNG absent ou vide",
                str(chemin.stat().st_size if chemin.exists() else "absent"),
            )
    except Exception:
        compteur.echec("SIG : page en erreur", traceback.format_exc())
    finally:
        if page is not None:
            page.close()


def main() -> None:
    application = installer_application()
    messages = _neutraliser_boites()
    compteur = CompteurResultats("TEST 8 — SIG et cartographie")
    donnees = lire_csv_simulation("Demographie_regions.csv")

    tester_contours(compteur)
    tester_page(compteur, donnees)

    if messages:
        compteur.avertissement("SIG : messages affichés", " | ".join(messages[:5]))

    compteur.finaliser("08_sig.txt")
    if compteur.echecs:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
