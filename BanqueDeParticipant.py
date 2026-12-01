from pathlib import Path
import pandas as pd
from Participant import Participant


class BanqueDeParticipant:
    COLONNES = [
        "id",
        "nom",
        "categorie",
        "nbTournoi",
        "victoire",
        "defaite",
        "nulle",
        "pointsPour",
        "pointsContre",
    ]

    def __init__(self, fichier):
        self.fichier = Path(fichier)
        self.banqueParticipant: list[Participant] = []
        self.charger(self.fichier)

    def charger(self, fichier=None):
        cible = Path(fichier or self.fichier)
        self.banqueParticipant = []

        if not cible.exists() or cible.stat().st_size == 0:
            return

        try:
            participantDF = pd.read_csv(cible)
        except pd.errors.EmptyDataError:
            return

        for _, row in participantDF.iterrows():
            participantEnCours = Participant(
                int(row["id"]),
                str(row["nom"]),
                str(row["categorie"]),
                int(row["nbTournoi"]),
                int(row["victoire"]),
                int(row["defaite"]),
                int(row["nulle"]),
                int(row["pointsPour"]),
                int(row["pointsContre"]),
            )
            self.banqueParticipant.append(participantEnCours)

    def trierParticipantUneCategorie(self, categorie):
        return [
            participant
            for participant in self.banqueParticipant
            if participant.categorie == categorie
        ]

    def rechercherParticipantid(self, id):
        for participant in self.banqueParticipant:
            if int(participant.id) == int(id):
                return participant
        return None

    def rechercherParticipantNom(self, nom):
        for participant in self.banqueParticipant:
            if participant.nom == nom:
                return participant
        return None

    def creerParticipant(self, id, nom, categorie, liste=None):
        participantEnCours = Participant(int(id), nom, categorie, 0, 0, 0, 0, 0, 0)
        self.banqueParticipant.append(participantEnCours)
        if liste is not None and liste is not self.banqueParticipant:
            liste.append(participantEnCours)
        return participantEnCours

    def sauvegarder(self, fichier=None, controlleur=None):
        cible = Path(fichier or self.fichier)
        liste_dicts = [
            {
                "id": int(p.id),
                "nom": p.nom,
                "categorie": p.categorie,
                "nbTournoi": int(p.nbTournoi),
                "victoire": int(p.fiche[0]),
                "defaite": int(p.fiche[1]),
                "nulle": int(p.fiche[2]),
                "pointsPour": int(p.points[0]),
                "pointsContre": int(p.points[1]),
            }
            for p in self.banqueParticipant
        ]
        df_modifie = pd.DataFrame(liste_dicts, columns=self.COLONNES)
        df_modifie.to_csv(cible, index=False, sep=",")