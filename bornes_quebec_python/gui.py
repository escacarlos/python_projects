"""Tkinter desktop interface for managing Quebec public-space fixtures."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from .bornes import (
    Borne,
    BorneAbsenteError,
    BorneDejaPresenteError,
    BorneFontaine,
    BorneStationnement,
    RegistreBorne,
    valider_point_cardinal,
)


class BorneDialog(tk.Toplevel):
    base_fields = (
        ("identifiant", "Identifiant"),
        ("identifiant_voie_publique", "Identifiant de la voie publique"),
        ("nom_topographique", "Nom topographique"),
        ("longitude", "Longitude"),
        ("latitude", "Latitude"),
    )
    extra_fields: tuple[tuple[str, str], ...] = ()

    def __init__(self, parent: tk.Misc, title: str) -> None:
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.result: Borne | None = None
        self._entries: dict[str, ttk.Entry] = {}

        form = ttk.Frame(self, padding=16)
        form.grid(row=0, column=0, sticky="nsew")
        for row, (key, label) in enumerate(self.base_fields + self.extra_fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=5)
            entry = ttk.Entry(form, width=34)
            if key in {"longitude", "latitude"}:
                entry.insert(0, "0")
            entry.grid(row=row, column=1, sticky="ew", pady=5)
            self._entries[key] = entry

        buttons = ttk.Frame(form)
        buttons.grid(row=len(self.base_fields + self.extra_fields), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(buttons, text="OK", command=self._valider).pack(side="left", padx=5)
        ttk.Button(buttons, text="Annuler", command=self.destroy).pack(side="left", padx=5)
        self.bind("<Return>", lambda _event: self._valider())
        self.bind("<Escape>", lambda _event: self.destroy())
        self.grab_set()
        self._entries["identifiant"].focus_set()

    def _valeurs_base(self) -> tuple[int, str, str, float, float]:
        identifiant = int(self._entries["identifiant"].get())
        if not 0 <= identifiant <= 999999:
            raise ValueError("L'identifiant doit être entre 0 et 999999.")
        longitude = float(self._entries["longitude"].get())
        latitude = float(self._entries["latitude"].get())
        if not -180 <= longitude <= 180:
            raise ValueError("La longitude doit être entre -180 et 180.")
        if not -90 <= latitude <= 90:
            raise ValueError("La latitude doit être entre -90 et 90.")
        return (
            identifiant,
            self._entries["identifiant_voie_publique"].get(),
            self._entries["nom_topographique"].get(),
            longitude,
            latitude,
        )

    def _creer_borne(self) -> Borne:
        raise NotImplementedError

    def _valider(self) -> None:
        try:
            self.result = self._creer_borne()
        except ValueError as error:
            messagebox.showerror("ERREUR", str(error), parent=self)
            return
        self.destroy()


class BorneFontaineDialog(BorneDialog):
    extra_fields = (("ville", "Ville"), ("arrondissement", "Arrondissement"))

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, "Ajouter une borne fontaine")

    def _creer_borne(self) -> BorneFontaine:
        identifiant, voie, nom, longitude, latitude = self._valeurs_base()
        ville = self._entries["ville"].get()
        arrondissement = self._entries["arrondissement"].get()
        if ville.casefold() in {"québec", "quebec", "qc"} and not arrondissement:
            raise ValueError("L'arrondissement ne doit pas être vide pour la ville de Québec.")
        return BorneFontaine(
            identifiant, voie, nom, longitude, latitude, ville, arrondissement
        )


class BorneStationnementDialog(BorneDialog):
    extra_fields = (("num_borne", "Numéro de borne"), ("cote_rue", "Côté de rue (N, S, E, O)"))

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, "Ajouter une borne de stationnement")

    def _creer_borne(self) -> BorneStationnement:
        identifiant, voie, nom, longitude, latitude = self._valeurs_base()
        numero = int(self._entries["num_borne"].get())
        if not 0 <= numero <= 9999:
            raise ValueError("Le numéro de borne doit avoir entre 1 et 4 chiffres.")
        cote = self._entries["cote_rue"].get()
        if not valider_point_cardinal(cote):
            raise ValueError("Côté de rue invalide : choisissez N, S, E, O ou vide.")
        return BorneStationnement(
            identifiant, voie, nom, longitude, latitude, numero, cote
        )


class SupprimerBorneDialog(tk.Toplevel):
    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self.title("Supprimer une borne")
        self.resizable(False, False)
        self.transient(parent)
        self.identifiant: int | None = None
        form = ttk.Frame(self, padding=16)
        form.grid(row=0, column=0)
        ttk.Label(form, text="Identifiant de la borne à supprimer :").grid(
            row=0, column=0, padx=(0, 10), pady=5
        )
        self._entry = ttk.Entry(form, width=18)
        self._entry.grid(row=0, column=1, pady=5)
        buttons = ttk.Frame(form)
        buttons.grid(row=1, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(buttons, text="OK", command=self._valider).pack(side="left", padx=5)
        ttk.Button(buttons, text="Annuler", command=self.destroy).pack(side="left", padx=5)
        self.bind("<Return>", lambda _event: self._valider())
        self.bind("<Escape>", lambda _event: self.destroy())
        self.grab_set()
        self._entry.focus_set()

    def _valider(self) -> None:
        try:
            identifiant = int(self._entry.get())
        except ValueError:
            messagebox.showerror("ERREUR", "Veuillez entrer un identifiant valide.", parent=self)
            return
        if not 0 <= identifiant <= 999999:
            messagebox.showerror(
                "ERREUR", "L'identifiant doit être entre 0 et 999999.", parent=self
            )
            return
        self.identifiant = identifiant
        self.destroy()


class BornesApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Bornes de la ville de Québec")
        self.geometry("760x560")
        self.minsize(600, 400)
        self.registre = RegistreBorne("bornes de l'agglomération de la ville de Québec")

        menu_bar = tk.Menu(self)
        menu = tk.Menu(menu_bar, tearoff=False)
        ajouter = tk.Menu(menu, tearoff=False)
        ajouter.add_command(label="Borne Fontaine", command=self.ajouter_borne_fontaine)
        ajouter.add_command(
            label="Borne Stationnement", command=self.ajouter_borne_stationnement
        )
        menu.add_cascade(label="Ajouter une Borne", menu=ajouter)
        menu.add_command(label="Supprimer une Borne", command=self.supprimer_borne)
        menu.add_separator()
        menu.add_command(label="Quitter", command=self.destroy)
        menu_bar.add_cascade(label="Menu", menu=menu)
        self.config(menu=menu_bar)

        self.affichage = tk.Text(self, wrap="word", state="disabled", padx=10, pady=10)
        self.affichage.pack(fill="both", expand=True, padx=10, pady=10)
        self._actualiser()

    def _actualiser(self) -> None:
        self.affichage.configure(state="normal")
        self.affichage.delete("1.0", "end")
        self.affichage.insert("1.0", self.registre.req_registre_borne_formate())
        self.affichage.configure(state="disabled")

    def _ajouter(self, dialog_type: type[BorneDialog]) -> None:
        dialog = dialog_type(self)
        self.wait_window(dialog)
        if dialog.result is None:
            return
        try:
            self.registre.ajoute_borne(dialog.result)
        except BorneDejaPresenteError as error:
            messagebox.showerror("ERREUR", str(error), parent=self)
        self._actualiser()

    def ajouter_borne_fontaine(self) -> None:
        self._ajouter(BorneFontaineDialog)

    def ajouter_borne_stationnement(self) -> None:
        self._ajouter(BorneStationnementDialog)

    def supprimer_borne(self) -> None:
        dialog = SupprimerBorneDialog(self)
        self.wait_window(dialog)
        if dialog.identifiant is None:
            return
        try:
            self.registre.supprime_borne(dialog.identifiant)
        except BorneAbsenteError as error:
            messagebox.showerror("ERREUR", str(error), parent=self)
        self._actualiser()


def main() -> None:
    BornesApp().mainloop()
