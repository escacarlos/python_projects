"""Validation helpers for the parking-borne CSV data format."""

from __future__ import annotations

import csv
import io
from math import isfinite

from .bornes import est_nombre, valider_point_cardinal


ENTETE_BORNES_STATIONNEMENT = (
    "ID,NO_BORNE,COTE_RUE,ID_VOIE_PUBLIQUE,"
    "NOM_TOPOGRAPHIQUE,LONGITUDE,LATITUDE"
)


def valide_ligne_csv_borne_stationnement(ligne: str) -> bool:
    try:
        champs = next(csv.reader([ligne], strict=True))
    except (csv.Error, StopIteration):
        return False

    if len(champs) != 7:
        return False
    identifiant, numero, cote, voie, nom, longitude_text, latitude_text = champs
    if not identifiant or not numero or not nom or not longitude_text or not latitude_text:
        return False
    if not est_nombre(identifiant) or not est_nombre(numero):
        return False
    if not est_nombre(voie) or not valider_point_cardinal(cote):
        return False
    if int(numero) >= 10000:
        return False

    try:
        longitude = float(longitude_text)
        latitude = float(latitude_text)
    except ValueError:
        return False
    if not isfinite(longitude) or not isfinite(latitude):
        return False
    return int(longitude) == -71 and int(latitude) == 46


def valide_fichier_bornes_stationnement(contenu: str) -> bool:
    lignes = contenu.splitlines()
    if len(lignes) < 3 or lignes[0] != ENTETE_BORNES_STATIONNEMENT or lignes[-1] != "":
        return False
    return all(
        ligne and valide_ligne_csv_borne_stationnement(ligne)
        for ligne in lignes[1:-1]
    )


def lire_fichier_bornes_stationnement(texte: io.TextIOBase) -> bool:
    return valide_fichier_bornes_stationnement(texte.read())
