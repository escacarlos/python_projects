"""Domain model and registry for Quebec public-space fixtures."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from math import isfinite


class BorneError(ValueError):
    """Base exception for registry operations and invalid borne data."""


class BorneDejaPresenteError(BorneError):
    """Raised when an equal borne is already registered."""


class BorneAbsenteError(BorneError):
    """Raised when no registered borne has the requested identifier."""


def est_nombre(value: str) -> bool:
    """Return whether a string contains only ASCII digits (including empty)."""
    return all("0" <= character <= "9" for character in value)


def valider_point_cardinal(value: str) -> bool:
    return value in {"", "N", "S", "E", "O"}


def _format_nombre(value: float) -> str:
    return format(value, ".6g")


@dataclass(eq=False, frozen=True)
class Borne:
    identifiant: int
    identifiant_voie_publique: str
    nom_topographique: str
    longitude: float
    latitude: float

    __hash__ = None

    def __post_init__(self) -> None:
        if isinstance(self.identifiant, bool) or not isinstance(self.identifiant, int):
            raise BorneError("L'identifiant de la borne doit être un entier.")
        if self.identifiant < 0:
            raise BorneError("L'identifiant de la borne ne peut pas être négatif.")
        if not est_nombre(self.identifiant_voie_publique):
            raise BorneError("L'identifiant de la voie publique doit être un nombre.")
        if not self.nom_topographique:
            raise BorneError("Le nom topographique ne doit pas être vide.")
        for label, value in (("longitude", self.longitude), ("latitude", self.latitude)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise BorneError(f"La {label} doit être un nombre fini.")
            if not isfinite(value):
                raise BorneError(f"La {label} doit être un nombre fini.")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Borne):
            return NotImplemented
        return (
            self.identifiant,
            self.identifiant_voie_publique,
            self.nom_topographique,
            self.longitude,
            self.latitude,
        ) == (
            other.identifiant,
            other.identifiant_voie_publique,
            other.nom_topographique,
            other.longitude,
            other.latitude,
        )

    def asg_nom_topographique(self, nom: str) -> None:
        if not nom:
            raise BorneError("Le nom topographique ne doit pas être vide.")
        object.__setattr__(self, "nom_topographique", nom)

    def req_borne_formatee(self) -> str:
        lignes = [f"Identifiant de la borne : {self.identifiant}"]
        if self.identifiant_voie_publique:
            lignes.append(f"Voie publique : {self.identifiant_voie_publique}")
        lignes.extend(
            [
                f"Longitude : {_format_nombre(self.longitude)}",
                f"Latitude : {_format_nombre(self.latitude)}",
            ]
        )
        if self.identifiant_voie_publique:
            lignes.insert(2, f"Nom topographique : {self.nom_topographique}")
        else:
            lignes.insert(1, f"Nom topographique : {self.nom_topographique}")
        return "\n".join(lignes) + "\n"


@dataclass(eq=False, frozen=True)
class BorneFontaine(Borne):
    ville: str
    arrondissement: str

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.ville == "Québec" and not self.arrondissement:
            raise BorneError("L'arrondissement ne doit pas être vide pour la ville de Québec.")

    def req_borne_formatee(self) -> str:
        return (
            "Borne fontaine\n"
            "----------------------------------------------\n"
            f"{super().req_borne_formatee()}"
            f"Ville : {self.ville}\n"
            f"Arrondissement : {self.arrondissement}\n"
        )


@dataclass(eq=False, frozen=True)
class BorneStationnement(Borne):
    num_borne: int
    cote_rue: str

    def __post_init__(self) -> None:
        super().__post_init__()
        if isinstance(self.num_borne, bool) or not isinstance(self.num_borne, int):
            raise BorneError("Le numéro de borne doit être un entier.")
        if self.num_borne >= 10000:
            raise BorneError("Le numéro de borne doit avoir au maximum quatre chiffres.")
        if not valider_point_cardinal(self.cote_rue):
            raise BorneError("Le côté de rue doit être N, S, E, O ou vide.")

    def req_borne_formatee(self) -> str:
        return (
            "Borne de stationnement\n"
            "----------------------------------------------\n"
            f"{super().req_borne_formatee()}"
            f"Numero de la borne : {self.num_borne}\n"
            f"Cote de la rue : {self.cote_rue}\n"
        )


class RegistreBorne:
    def __init__(self, nom: str) -> None:
        if not nom:
            raise BorneError("Le nom du registre ne doit pas être vide.")
        self._nom = nom
        self._bornes: list[Borne] = []

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def bornes(self) -> tuple[Borne, ...]:
        return tuple(deepcopy(self._bornes))

    @property
    def nombre_bornes(self) -> int:
        return len(self._bornes)

    def ajoute_borne(self, borne: Borne) -> None:
        if not isinstance(borne, Borne):
            raise TypeError("Le registre accepte uniquement des objets Borne.")
        if any(existing == borne for existing in self._bornes):
            raise BorneDejaPresenteError(
                f"Impossible d'ajouter:\n\n{borne.req_borne_formatee()}\n"
                "Elle est déjà présente."
            )
        self._bornes.append(deepcopy(borne))

    def supprime_borne(self, identifiant: int) -> None:
        retained = [borne for borne in self._bornes if borne.identifiant != identifiant]
        if len(retained) == len(self._bornes):
            raise BorneAbsenteError(
                f"Impossible de supprimer la borne {identifiant}, elle est absente."
            )
        self._bornes = retained

    def req_registre_borne_formate(self) -> str:
        contenu = f"\nContenu du registre :\n\nRegistre : {self.nom}\n\n"
        for borne in self._bornes:
            contenu += "----------------------------------------------\n"
            contenu += borne.req_borne_formatee() + "\n"
        return contenu + "----------------------------------------------\n"
