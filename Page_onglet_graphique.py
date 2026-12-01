import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class Page_onglet_graphique(ctk.CTkFrame):
    def __init__(self, master=None, controlleur=None):
        super().__init__(master, fg_color="white")
        self.master = master
        self.controlleur = controlleur

        # Un peu plus gros et carré au départ + options personnalisables
        self.largeur_fig = 3.2
        self.hauteur_fig = 3.2
        self.epaisseur_barres = 0.6
        self.couleur_barres = "#2563eb"
        self.type_graphique = "Barres"  # "Barres" ou "Circulaire"

        self.fig = None
        self.ax = None
        self.canvas = None
        self.noms = []
        self.points = []

        self.slider_hauteur = None
        self.slider_epaisseur = None
        self.menu_couleur = None
        self.labels_desactivables = []

        self.show_page()

    # Retrouver le nom d'un joueur avec son ID
    def nom_joueur(self, pid):
        if pid is None:
            return "REPOS"

        participants = getattr(self.controlleur, "mes_participants", None)
        banque = getattr(participants, "banqueParticipant", []) if participants else []

        for joueur in banque:
            if int(joueur.id) == int(pid):
                return joueur.nom

        return f"Joueur #{pid}"

    def _charger_donnees_classement(self):
        tournoi = getattr(self.controlleur, "tournoi_actuel", None)
        banque = getattr(self.controlleur, "mes_tournois", None)

        if tournoi is None or banque is None:
            return None, [], []

        nom_tournoi = (
            tournoi.get("nom", "Tournoi")
            if isinstance(tournoi, dict)
            else getattr(tournoi, "nom", "Tournoi")
        )
        classement = banque.classement(tournoi)

        if classement is None or classement.empty:
            return nom_tournoi, [], []

        noms = [self.nom_joueur(pid) for pid in classement["ID"]]
        points = classement["Points"].tolist()
        return nom_tournoi, noms, points

    def _tracer_graphique(self):
        if not self.noms or not self.points:
            return

        if self.fig is not None:
            plt.close(self.fig)

        self.fig, self.ax = plt.subplots(
            figsize=(self.largeur_fig, self.hauteur_fig),
            dpi=100,
        )

        if self.type_graphique == "Circulaire":
            valeurs_pie = self.points if sum(self.points) > 0 else [1] * len(self.points)
            palette_autres = ["#16a34a", "#dc2626", "#7c3aed", "#f59e0b", "#06b6d4"]
            couleurs_pie = [
                "#2563eb" if i == 0 else palette_autres[(i - 1) % len(palette_autres)]
                for i in range(len(valeurs_pie))
            ]
            self.ax.pie(
                valeurs_pie,
                labels=self.noms,
                autopct="%1.1f%%" if sum(self.points) > 0 else None,
                startangle=90,
                colors=couleurs_pie,
                wedgeprops=dict(edgecolor="white", linewidth=1.5),
            )
            self.ax.set(aspect="equal")
        else:
            self.ax.bar(
                self.noms,
                self.points,
                width=self.epaisseur_barres,
                color=self.couleur_barres,
            )
            self.ax.set_ylabel("Points")
            self.ax.tick_params(axis="x", rotation=20)

        self.ax.set_title("Classement du tournoi")
        self.fig.tight_layout()

        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.zone_graphique)
        self.canvas.draw()

        widget = self.canvas.get_tk_widget()
        widget.pack(anchor="center", expand=True)

    def _mettre_a_jour_etat_options(self):
        est_circulaire = self.type_graphique == "Circulaire"
        etat = "disabled" if est_circulaire else "normal"
        couleur_texte = "#94a3b8" if est_circulaire else "black"

        if self.slider_hauteur is not None:
            self.slider_hauteur.configure(state=etat)
        if self.slider_epaisseur is not None:
            self.slider_epaisseur.configure(state=etat)
        if self.menu_couleur is not None:
            self.menu_couleur.configure(state=etat)

        for lbl in self.labels_desactivables:
            lbl.configure(text_color=couleur_texte)

    def _changer_type_graphique(self, choix):
        self.type_graphique = choix
        self._mettre_a_jour_etat_options()
        self._tracer_graphique()

    def _changer_largeur(self, valeur):
        self.largeur_fig = float(valeur)
        self._tracer_graphique()

    def _changer_hauteur(self, valeur):
        self.hauteur_fig = float(valeur)
        self._tracer_graphique()

    def _changer_epaisseur(self, valeur):
        self.epaisseur_barres = float(valeur)
        self._tracer_graphique()

    def _changer_couleur(self, choix):
        couleurs = {
            "Bleu": "#2563eb",
            "Vert": "#16a34a",
            "Rouge": "#dc2626",
            "Violet": "#7c3aed",
        }
        self.couleur_barres = couleurs.get(choix, "#2563eb")
        self._tracer_graphique()

    def _construire_barre_options(self, parent):
        barre = ctk.CTkFrame(parent, fg_color="#f1f5f9", corner_radius=10)
        barre.pack(side="bottom", fill="x", padx=15, pady=(4, 8))
        self.labels_desactivables = []

        # Option 1 : Type de graphique
        ctk.CTkLabel(
            barre,
            text="Type",
            text_color="black",
            font=("Arial", 11),
        ).pack(side="left", padx=(10, 4), pady=6)

        menu_type = ctk.CTkOptionMenu(
            barre,
            values=["Barres", "Circulaire"],
            width=95,
            command=self._changer_type_graphique,
        )
        menu_type.set(self.type_graphique)
        menu_type.pack(side="left", padx=(0, 10), pady=6)

        # Option 2 : Largeur
        ctk.CTkLabel(
            barre,
            text="Largeur",
            text_color="black",
            font=("Arial", 11),
        ).pack(side="left", padx=(4, 4), pady=6)

        slider_largeur = ctk.CTkSlider(
            barre,
            from_=1.8,
            to=6.5,
            width=75,
            command=self._changer_largeur,
        )
        slider_largeur.set(self.largeur_fig)
        slider_largeur.pack(side="left", padx=(0, 8), pady=6)

        # Option 3 : Hauteur
        lbl_hauteur = ctk.CTkLabel(
            barre,
            text="Hauteur",
            text_color="black",
            font=("Arial", 11),
        )
        lbl_hauteur.pack(side="left", padx=(4, 4), pady=6)
        self.labels_desactivables.append(lbl_hauteur)

        self.slider_hauteur = ctk.CTkSlider(
            barre,
            from_=1.6,
            to=4.0,
            width=75,
            command=self._changer_hauteur,
        )
        self.slider_hauteur.set(self.hauteur_fig)
        self.slider_hauteur.pack(side="left", padx=(0, 8), pady=6)

        # Option 4 : Épaisseur des barres
        lbl_epaisseur = ctk.CTkLabel(
            barre,
            text="Épaisseur",
            text_color="black",
            font=("Arial", 11),
        )
        lbl_epaisseur.pack(side="left", padx=(4, 4), pady=6)
        self.labels_desactivables.append(lbl_epaisseur)

        self.slider_epaisseur = ctk.CTkSlider(
            barre,
            from_=0.2,
            to=0.9,
            width=75,
            command=self._changer_epaisseur,
        )
        self.slider_epaisseur.set(self.epaisseur_barres)
        self.slider_epaisseur.pack(side="left", padx=(0, 8), pady=6)

        # Option 5 : Couleur
        lbl_couleur = ctk.CTkLabel(
            barre,
            text="Couleur",
            text_color="black",
            font=("Arial", 11),
        )
        lbl_couleur.pack(side="left", padx=(4, 4), pady=6)
        self.labels_desactivables.append(lbl_couleur)

        self.menu_couleur = ctk.CTkOptionMenu(
            barre,
            values=["Bleu", "Vert", "Rouge", "Violet"],
            width=85,
            command=self._changer_couleur,
        )
        self.menu_couleur.set("Bleu")
        self.menu_couleur.pack(side="left", padx=(0, 10), pady=6)

        self._mettre_a_jour_etat_options()

    def show_page(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.frame_page = ctk.CTkFrame(self, width=768, height=432, fg_color="white")
        self.frame_page.pack(fill="both", expand=True)

        nom_tournoi, self.noms, self.points = self._charger_donnees_classement()

        # Titre en haut
        titre = ctk.CTkLabel(
            self.frame_page,
            text=f"Graphique du tournoi : {nom_tournoi or 'Aucun tournoi'}",
            font=("Arial", 18, "bold"),
            text_color="black",
        )
        titre.pack(side="top", pady=(10, 4))

        # Boutons de navigation en bas de la page
        boutons = ctk.CTkFrame(self.frame_page, fg_color="white")
        boutons.pack(side="bottom", pady=(0, 10))

        from accueil import Accueil
        ctk.CTkButton(
            boutons,
            text="Aller à l'ACCUEIL",
            fg_color="blue",
            command=lambda: self.controlleur.changer_page(Accueil),
        ).pack(side="left", padx=10)

        def retourner_tournoi():
            from Page_Gerer_Tournoi import Page_Gerer_Tournoi
            self.controlleur.changer_page(Page_Gerer_Tournoi)

        ctk.CTkButton(
            boutons,
            text="Retourner au tournoi",
            fg_color="blue",
            command=retourner_tournoi,
        ).pack(side="left", padx=10)

        # Barre d'options sous le graphique
        self._construire_barre_options(self.frame_page)

        # Zone principale du graphique au centre
        self.zone_graphique = ctk.CTkFrame(self.frame_page, fg_color="white")
        self.zone_graphique.pack(side="top", fill="both", expand=True, padx=15)

        if self.noms and self.points:
            self._tracer_graphique()
        else:
            ctk.CTkLabel(
                self.zone_graphique,
                text="Aucune donnée de classement disponible pour ce tournoi.",
                text_color="black",
            ).pack(expand=True)

    def destroy(self):
        if self.canvas is not None:
            try:
                self.canvas.get_tk_widget().destroy()
            except Exception:
                pass
        if self.fig is not None:
            try:
                plt.close(self.fig)
            except Exception:
                pass
        super().destroy()