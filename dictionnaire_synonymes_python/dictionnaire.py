from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import TextIO


@dataclass
class _Node:
    radical: str
    flexions: list[str] = field(default_factory=list)
    groupes: list[int] = field(default_factory=list)
    hauteur: int = 0
    gauche: _Node | None = None
    droit: _Node | None = None


class DicoSynonymes:
    """AVL-backed dictionary of radicals, inflections, and synonym senses."""

    def __init__(self, fichier: str | Path | TextIO | None = None):
        self._racine: _Node | None = None
        self._noeuds: dict[str, _Node] = {}
        self._groupes: list[list[str] | None] = []
        if fichier is not None:
            self.chargerDicoSynonyme(fichier)

    @staticmethod
    def _hauteur(noeud: _Node | None) -> int:
        return noeud.hauteur if noeud else -1

    @classmethod
    def _actualiser(cls, noeud: _Node) -> None:
        noeud.hauteur = 1 + max(cls._hauteur(noeud.gauche), cls._hauteur(noeud.droit))

    @classmethod
    def _tourner_droite(cls, racine: _Node) -> _Node:
        nouvelle_racine = racine.gauche
        assert nouvelle_racine is not None
        racine.gauche = nouvelle_racine.droit
        nouvelle_racine.droit = racine
        cls._actualiser(racine)
        cls._actualiser(nouvelle_racine)
        return nouvelle_racine

    @classmethod
    def _tourner_gauche(cls, racine: _Node) -> _Node:
        nouvelle_racine = racine.droit
        assert nouvelle_racine is not None
        racine.droit = nouvelle_racine.gauche
        nouvelle_racine.gauche = racine
        cls._actualiser(racine)
        cls._actualiser(nouvelle_racine)
        return nouvelle_racine

    @classmethod
    def _equilibrer(cls, noeud: _Node) -> _Node:
        cls._actualiser(noeud)
        desequilibre = cls._hauteur(noeud.gauche) - cls._hauteur(noeud.droit)
        if desequilibre > 1:
            assert noeud.gauche is not None
            if cls._hauteur(noeud.gauche.droit) > cls._hauteur(noeud.gauche.gauche):
                noeud.gauche = cls._tourner_gauche(noeud.gauche)
            return cls._tourner_droite(noeud)
        if desequilibre < -1:
            assert noeud.droit is not None
            if cls._hauteur(noeud.droit.gauche) > cls._hauteur(noeud.droit.droit):
                noeud.droit = cls._tourner_droite(noeud.droit)
            return cls._tourner_gauche(noeud)
        return noeud

    @classmethod
    def _inserer(cls, noeud: _Node | None, radical: str) -> _Node:
        if noeud is None:
            return _Node(radical)
        if radical < noeud.radical:
            noeud.gauche = cls._inserer(noeud.gauche, radical)
        elif radical > noeud.radical:
            noeud.droit = cls._inserer(noeud.droit, radical)
        else:
            raise ValueError(f"Le radical existe déjà: {radical}")
        return cls._equilibrer(noeud)

    @classmethod
    def _extraire_minimum(cls, noeud: _Node) -> tuple[_Node, _Node | None]:
        if noeud.gauche is None:
            return noeud, noeud.droit
        minimum, noeud.gauche = cls._extraire_minimum(noeud.gauche)
        return minimum, cls._equilibrer(noeud)

    @classmethod
    def _supprimer(cls, noeud: _Node | None, radical: str) -> _Node | None:
        if noeud is None:
            return None
        if radical < noeud.radical:
            noeud.gauche = cls._supprimer(noeud.gauche, radical)
        elif radical > noeud.radical:
            noeud.droit = cls._supprimer(noeud.droit, radical)
        else:
            if noeud.gauche is None:
                return noeud.droit
            if noeud.droit is None:
                return noeud.gauche
            successeur, nouveau_droit = cls._extraire_minimum(noeud.droit)
            successeur.gauche = noeud.gauche
            successeur.droit = nouveau_droit
            noeud = successeur
        return cls._equilibrer(noeud)

    def _obtenir_noeud(self, radical: str) -> _Node:
        try:
            return self._noeuds[radical]
        except KeyError as exc:
            raise ValueError(f"Le radical n'existe pas: {radical}") from exc

    def _parcours_infixe(self) -> list[str]:
        radicaux: list[str] = []
        pile: list[_Node] = []
        noeud = self._racine
        while noeud is not None or pile:
            while noeud is not None:
                pile.append(noeud)
                noeud = noeud.gauche
            noeud = pile.pop()
            radicaux.append(noeud.radical)
            noeud = noeud.droit
        return radicaux

    def ajouterRadical(self, motRadical: str) -> None:
        if not motRadical:
            raise ValueError("Un radical ne peut pas être vide")
        self._racine = self._inserer(self._racine, motRadical)
        noeud = self._racine
        while noeud is not None and noeud.radical != motRadical:
            noeud = noeud.gauche if motRadical < noeud.radical else noeud.droit
        assert noeud is not None
        self._noeuds[motRadical] = noeud

    def ajouterFlexion(self, motRadical: str, motFlexion: str) -> None:
        if not motFlexion:
            raise ValueError("Une flexion ne peut pas être vide")
        if motRadical not in self._noeuds:
            self.ajouterRadical(motRadical)
        noeud = self._noeuds[motRadical]
        if motFlexion in noeud.flexions:
            raise ValueError(f"La flexion est déjà présente: {motFlexion}")
        noeud.flexions.append(motFlexion)

    def ajouterSynonyme(self, motRadical: str, motSynonyme: str, numGroupe: int = -1) -> int:
        noeud_radical = self._obtenir_noeud(motRadical)
        if not motSynonyme:
            raise ValueError("Un synonyme ne peut pas être vide")
        if numGroupe < -1:
            raise ValueError("numGroupe doit être supérieur ou égal à -1")
        if numGroupe >= 0:
            if numGroupe >= len(self._groupes) or self._groupes[numGroupe] is None:
                raise ValueError(f"Groupe de synonymes invalide: {numGroupe}")
            groupe = self._groupes[numGroupe]
            assert groupe is not None
            if motRadical not in groupe:
                raise ValueError(f"{motRadical} n'appartient pas au groupe {numGroupe}")
            if motSynonyme in groupe:
                raise ValueError(f"Synonyme déjà présent dans le groupe: {motSynonyme}")
        else:
            if motSynonyme == motRadical:
                raise ValueError("Un radical ne peut pas être son propre synonyme")
            numGroupe = len(self._groupes)
            self._groupes.append([motRadical])
            noeud_radical.groupes.append(numGroupe)

        if motSynonyme not in self._noeuds:
            self.ajouterRadical(motSynonyme)
        self._groupes[numGroupe].append(motSynonyme)  # type: ignore[union-attr]
        noeud_synonyme = self._noeuds[motSynonyme]
        if numGroupe not in noeud_synonyme.groupes:
            noeud_synonyme.groupes.append(numGroupe)
        return numGroupe

    def supprimerRadical(self, motRadical: str) -> None:
        noeud = self._obtenir_noeud(motRadical)
        for numero in list(noeud.groupes):
            groupe = self._groupes[numero]
            if groupe is None:
                continue
            groupe.remove(motRadical)
            if len(groupe) < 2:
                self._groupes[numero] = None
                for radical_restant in groupe:
                    autre = self._noeuds.get(radical_restant)
                    if autre is not None and numero in autre.groupes:
                        autre.groupes.remove(numero)
        self._racine = self._supprimer(self._racine, motRadical)
        del self._noeuds[motRadical]

    def supprimerFlexion(self, motRadical: str, motFlexion: str) -> None:
        noeud = self._obtenir_noeud(motRadical)
        try:
            noeud.flexions.remove(motFlexion)
        except ValueError as exc:
            raise ValueError(f"La flexion n'existe pas: {motFlexion}") from exc

    def supprimerSynonyme(self, motRadical: str, motSynonyme: str, numGroupe: int) -> None:
        noeud_radical = self._obtenir_noeud(motRadical)
        noeud_synonyme = self._obtenir_noeud(motSynonyme)
        if numGroupe < 0 or numGroupe >= len(self._groupes):
            raise ValueError(f"Groupe de synonymes invalide: {numGroupe}")
        groupe = self._groupes[numGroupe]
        if groupe is None or motRadical not in groupe or motSynonyme not in groupe or motRadical == motSynonyme:
            raise ValueError("Le synonyme ne fait pas partie du groupe demandé")
        groupe.remove(motSynonyme)
        if numGroupe in noeud_synonyme.groupes and motSynonyme not in groupe:
            noeud_synonyme.groupes.remove(numGroupe)
        if len(groupe) < 2:
            self._groupes[numGroupe] = None
            for radical_restant in groupe:
                restant = self._noeuds[radical_restant]
                if numGroupe in restant.groupes:
                    restant.groupes.remove(numGroupe)
        if numGroupe not in noeud_radical.groupes and self._groupes[numGroupe] is not None:
            raise RuntimeError("Membership invariant was broken while removing a synonym")

    def estVide(self) -> bool:
        return not self._noeuds

    def nombreRadicaux(self) -> int:
        return len(self._noeuds)

    def rechercherRadical(self, mot: str) -> str:
        if not self._noeuds:
            raise ValueError("L'arbre est vide")
        meilleur = max(self._parcours_infixe(), key=lambda radical: self.similitude(mot, radical))
        if mot not in self._noeuds[meilleur].flexions:
            raise ValueError(f"La flexion n'est pas présente: {mot}")
        return meilleur

    @staticmethod
    def similitude(mot1: str, mot2: str) -> float:
        longueur = max(len(mot1), len(mot2))
        if longueur == 0:
            return 1.0
        commun = min(len(mot1), len(mot2))
        return sum(mot1[index] == mot2[index] for index in range(commun)) / longueur

    def getNombreSens(self, radical: str) -> int:
        return len(self._obtenir_noeud(radical).groupes)

    def getGroupes(self, radical: str) -> list[int]:
        return list(self._obtenir_noeud(radical).groupes)

    def _groupe_du_sens(self, radical: str, position: int) -> list[str]:
        noeud = self._obtenir_noeud(radical)
        if position < 0 or position >= len(noeud.groupes):
            raise ValueError(f"Position de sens invalide: {position}")
        groupe = self._groupes[noeud.groupes[position]]
        if groupe is None:
            raise RuntimeError("Membership invariant refers to a removed synonym group")
        return groupe

    def getSens(self, radical: str, position: int) -> str:
        synonymes = [mot for mot in self._groupe_du_sens(radical, position) if mot != radical]
        if not synonymes:
            raise ValueError("Le groupe ne contient aucun synonyme")
        return synonymes[0]

    def getSynonymes(self, radical: str, position: int) -> list[str]:
        return [mot for mot in self._groupe_du_sens(radical, position) if mot != radical]

    def getFlexions(self, radical: str) -> list[str]:
        return list(self._obtenir_noeud(radical).flexions)

    def estArbreAVL(self) -> bool:
        def verifier(noeud: _Node | None, minimum: str | None, maximum: str | None) -> tuple[bool, int]:
            if noeud is None:
                return True, -1
            if (minimum is not None and noeud.radical <= minimum) or (maximum is not None and noeud.radical >= maximum):
                return False, -1
            gauche_ok, hauteur_gauche = verifier(noeud.gauche, minimum, noeud.radical)
            droit_ok, hauteur_droit = verifier(noeud.droit, noeud.radical, maximum)
            hauteur = 1 + max(hauteur_gauche, hauteur_droit)
            correct = (
                gauche_ok and droit_ok
                and abs(hauteur_gauche - hauteur_droit) <= 1
                and noeud.hauteur == hauteur
            )
            return correct, hauteur

        return verifier(self._racine, None, None)[0]

    def chargerDicoSynonyme(self, fichier: str | Path | TextIO) -> None:
        if hasattr(fichier, "read"):
            if getattr(fichier, "closed", False):
                raise ValueError("Le fichier n'est pas ouvert")
            contenu = fichier.read()
        else:
            contenu = Path(fichier).read_text(encoding="utf-8")

        lignes = [ligne.strip() for ligne in contenu.splitlines()]
        try:
            separateur = lignes.index("$")
        except ValueError as exc:
            raise ValueError("Le fichier doit contenir une ligne '$' séparant les groupes") from exc

        charge = DicoSynonymes()
        definitions = lignes[:separateur]
        if len(definitions) % 2:
            raise ValueError("Chaque radical doit être suivi d'une ligne de flexions")
        for index in range(0, len(definitions), 2):
            radical = definitions[index]
            if not radical:
                raise ValueError("Un radical ne peut pas être vide")
            charge.ajouterRadical(radical)
            for flexion in definitions[index + 1].split():
                charge.ajouterFlexion(radical, flexion)

        for ligne in lignes[separateur + 1:]:
            mots = ligne.split()
            if not mots:
                continue
            if len(mots) < 2:
                raise ValueError(f"Un groupe de synonymes doit contenir au moins deux mots: {ligne}")
            radical, *synonymes = mots
            numero = -1
            for synonyme in synonymes:
                numero = charge.ajouterSynonyme(radical, synonyme, numero)

        self._racine = charge._racine
        self._noeuds = charge._noeuds
        self._groupes = charge._groupes

    def __str__(self) -> str:
        if self._racine is None:
            return ""
        lignes: list[str] = []
        file: deque[tuple[_Node, str]] = deque([(self._racine, "1")])
        while file:
            noeud, niveau = file.popleft()
            hauteur_gauche = self._hauteur(noeud.gauche)
            hauteur_droite = self._hauteur(noeud.droit)
            lignes.append(f"{noeud.radical}, {hauteur_gauche - hauteur_droite}, {niveau}")
            if noeud.gauche:
                file.append((noeud.gauche, niveau + ".1"))
            if noeud.droit:
                file.append((noeud.droit, niveau + ".2"))
        return "\n".join(lignes)
