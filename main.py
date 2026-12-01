from pathlib import Path
from tkinter import filedialog, messagebox
import zipfile
import customtkinter as ctk
import matplotlib.pyplot as plt
import pandas as pd
from accueil import Accueil
from BanqueDeParticipant import BanqueDeParticipant
from BanqueTournois import BanqueTournois


class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("768x432")
        self.title("TDS")
        self.protocol("WM_DELETE_WINDOW", lambda: self.quit("listesParticipants.csv"))
        self.page_actuelle = None
        self.mes_participants = BanqueDeParticipant("listesParticipants.csv")
        self.participant_actuel = None

        # Charger les tournois et leurs matchs depuis les fichiers CSV
        self.mes_tournois = BanqueTournois("tournois.csv", "matchs.csv")

        # Conserver le tournoi actuellement selectionne
        self.tournoi_actuel = None

        # Conserver les informations pendant la creation
        self.tournoi_en_creation = {}

        # Chemin du fichier des participants
        self.fichier_participants = "listesParticipants.csv"

        self.changer_page(Accueil)

    def changer_page(self, classe_nouvelle_page):
        if self.page_actuelle is not None:
            self.page_actuelle.destroy()

        self.page_actuelle = classe_nouvelle_page(master=self, controlleur=self)
        self.page_actuelle.pack(fill="both", expand=True)

    def exporter_sauvegarde_zip(self):
        # Sauvegarder d'abord l'état actuel dans les CSV
        self.mes_participants.sauvegarder(self.fichier_participants)
        self.mes_tournois.sauvegarder()

        fichier_zip = filedialog.asksaveasfilename(
            title="Exporter la sauvegarde",
            defaultextension=".zip",
            initialfile="sauvegarde_tournois.zip",
            filetypes=[("Archive ZIP", "*.zip")],
        )
        if not fichier_zip:
            return

        fichiers_csv = [
            Path(self.fichier_participants),
            Path(self.mes_tournois.fichier),
            Path(self.mes_tournois.fichier_matchs),
        ]

        with zipfile.ZipFile(fichier_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
            for chemin in fichiers_csv:
                if chemin.exists():
                    archive.write(chemin, arcname=chemin.name)

        # Remettre à zéro dans l'application et réécrire les CSV avec leurs colonnes
        self.mes_participants.banqueParticipant = []
        self.mes_participants.sauvegarder(self.fichier_participants)

        self.mes_tournois.tournois = []
        self.mes_tournois.sauvegarder()

        self.tournoi_actuel = None
        self.participant_actuel = None

        if isinstance(self.page_actuelle, Accueil):
            self.page_actuelle.show_accueil()

        messagebox.showinfo(
            "Exportation et remise à zéro",
            f"Sauvegarde exportée dans :\n{fichier_zip}\n\nLes données ont été remises à zéro dans l'application.",
        )

    def importer_sauvegarde_zip(self):
        fichier_zip = filedialog.askopenfilename(
            title="Importer une sauvegarde",
            filetypes=[("Archive ZIP", "*.zip")],
        )
        if not fichier_zip:
            return

        noms_attendus = [
            Path(self.fichier_participants).name,
            Path(self.mes_tournois.fichier).name,
            Path(self.mes_tournois.fichier_matchs).name,
        ]

        try:
            with zipfile.ZipFile(fichier_zip, mode="r") as archive:
                noms_dans_zip = set(archive.namelist())
                manquants = [nom for nom in noms_attendus if nom not in noms_dans_zip]

                if manquants:
                    messagebox.showerror(
                        "Importation impossible",
                        "Fichiers manquants dans l'archive :\n" + ", ".join(manquants),
                    )
                    return

                for nom in noms_attendus:
                    destination = Path(nom)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(nom) as source, open(destination, mode="wb") as cible:
                        cible.write(source.read())

        except zipfile.BadZipFile:
            messagebox.showerror("Erreur", "Le fichier sélectionné n'est pas une archive .zip valide.")
            return

        self.mes_participants.charger(self.fichier_participants)
        self.mes_tournois.charger()
        self.tournoi_actuel = None
        self.participant_actuel = None

        messagebox.showinfo("Importation", "Sauvegarde importée avec succès !")

        if isinstance(self.page_actuelle, Accueil):
            self.page_actuelle.show_accueil()

    def quit(self, fichier):
        liste_dicts = []
        for p in self.mes_participants.banqueParticipant:
            d = {
                "id": p.id,
                "nom": p.nom,
                "categorie": p.categorie,
                "nbTournoi": p.nbTournoi,
                "victoire": p.fiche[0],
                "defaite": p.fiche[1],
                "nulle": p.fiche[2],
                "pointsPour": p.points[0],
                "pointsContre": p.points[1],
            }
            liste_dicts.append(d)

        df_modifie = pd.DataFrame(liste_dicts, columns=BanqueDeParticipant.COLONNES)
        df_modifie.to_csv(fichier, index=False, sep=",")
        self.mes_tournois.sauvegarder()

        plt.close("all")
        self.destroy()


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()