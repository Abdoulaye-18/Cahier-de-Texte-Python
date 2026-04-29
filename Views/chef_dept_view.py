import customtkinter as ctk
from tkinter import messagebox, filedialog
from Models.utilisateurs import Utilisateur
from Models.cours import Cours
from Models.seances import Seance
from Models.classes import Classe, Filiere
from Utils.database import get_connection


class ChefDeptView(ctk.CTk):
    def __init__(self, user, on_logout):
        super().__init__()
        self.user = user
        self.on_logout = on_logout

        self.title(f"Chef de Département - {self.user.nom_complet}")
        self.geometry("1100x700")
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self._build_ui()
        self._center_window()

    def _center_window(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 1100) // 2
        y = (self.winfo_screenheight() - 700) // 2
        self.geometry(f"1100x700+{x}+{y}")

    def _build_ui(self):
        # ── Sidebar ───────────────────────────────────────
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#e3f2fd")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="📚 ESITEC",
                     font=ctk.CTkFont(family="Bahnschrift", size=18, weight="bold"),
                     text_color="#0d47a1").pack(pady=(25, 5))
        ctk.CTkLabel(self.sidebar, text="Chef de Département",
                     font=ctk.CTkFont(family="Bahnschrift", size=11),
                     text_color="#1565c0").pack()
        ctk.CTkLabel(self.sidebar, text=self.user.nom_complet,
                     font=ctk.CTkFont(family="Bahnschrift", size=12, weight="bold"),
                     text_color="#0d47a1").pack(pady=(10, 20))

        nav_items = [
            ("📊", "Tableau de bord", "dashboard"),
            ("👥", "Utilisateurs",    "users"),
            ("🏫", "Classes",         "classes"),
            ("📖", "Cours",           "cours"),
            ("📋", "Séances",         "seances"),
            ("📄", "Exporter",        "export"),
        ]
        for icon, label, key in nav_items:
            ctk.CTkButton(self.sidebar,
                          text=f"{icon}  {label}",
                          anchor="w", height=40,
                          font=ctk.CTkFont(family="Bahnschrift", size=13),
                          fg_color="transparent",
                          hover_color="#bbdefb",
                          text_color="#0d47a1",
                          command=lambda k=key: self._show_page(k)
                          ).pack(fill="x", padx=10, pady=3)

        ctk.CTkButton(self.sidebar,
                      text="🚪  Déconnexion",
                      anchor="w", height=40,
                      font=ctk.CTkFont(family="Bahnschrift", size=13),
                      fg_color="transparent",
                      hover_color="#ffcccc",
                      text_color="#c62828",
                      command=self._logout
                      ).pack(fill="x", padx=10, pady=3, side="bottom")

        # ── Zone principale ───────────────────────────────
        self.main_area = ctk.CTkFrame(self, corner_radius=0)
        self.main_area.pack(side="right", fill="both", expand=True)

        self._show_page("dashboard")

    def _show_page(self, page):
        for w in self.main_area.winfo_children():
            w.destroy()
        pages = {
            "dashboard": self._page_dashboard,
            "users":     self._page_utilisateurs,
            "classes":   self._page_classes,
            "cours":     self._page_cours,
            "seances":   self._page_seances,
            "export":    self._page_export,
        }
        if page in pages:
            pages[page]()

    # ── TABLEAU DE BORD ───────────────────────────────────
    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Tableau de Bord",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 20))

        stats   = Seance.statistiques()
        users   = Utilisateur.get_tous()
        classes = Classe.get_toutes()
        cours   = Cours.get_tous()

        cards = [
            ("👥 Utilisateurs",    len(users),                 "#81b3d0"),
            ("🏫 Classes",         len(classes),               "#81b3d0"),
            ("📖 Cours",           len(cours),                 "#81b3d0"),
            ("📋 Séances totales", stats.get("total", 0),      "#a0b8d8"),
            ("✅ Validées",        stats.get("validees", 0),   "#81b3d0"),
            ("⏳ En attente",      stats.get("en_attente", 0), "#d0b4c0"),
        ]

        grid = ctk.CTkFrame(frame, fg_color="transparent")
        grid.pack(fill="x")

        for i, (label, val, color) in enumerate(cards):
            card = ctk.CTkFrame(grid, fg_color=color, corner_radius=12, height=90)
            card.grid(row=i//3, column=i%3, padx=8, pady=8, sticky="ew")
            card.grid_propagate(False)
            grid.columnconfigure(i%3, weight=1)
            ctk.CTkLabel(card, text=str(val),
                         font=ctk.CTkFont(family="Bahnschrift", size=28, weight="bold"),
                         text_color="white").place(relx=0.5, rely=0.35, anchor="center")
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(family="Bahnschrift", size=12),
                         text_color="white").place(relx=0.5, rely=0.72, anchor="center")

        # Comptes en attente
        ctk.CTkLabel(frame, text="🔔 Comptes en attente de validation",
                     font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(anchor="w", pady=(25, 10))

        pending = Utilisateur.get_tous(statut="EN_ATTENTE")
        if not pending:
            ctk.CTkLabel(frame, text="✅ Aucun compte en attente.",
                         text_color="gray").pack(anchor="w")
        else:
            for u in pending:
                row = ctk.CTkFrame(frame, height=50, corner_radius=8)
                row.pack(fill="x", pady=3)
                row.pack_propagate(False)
                role_map = {
                    "ENSEIGNANT":        "Enseignant",
                    "RESPONSABLE_CLASSE": "Responsable de classe"
                }
                ctk.CTkLabel(row,
                             text=f"  {u.nom_complet}  —  {role_map.get(u.role, u.role)}  ({u.email})",
                             font=ctk.CTkFont(family="Bahnschrift", size=13)).place(relx=0, rely=0.5, anchor="w")
                ctk.CTkButton(row, text="✅ Valider", width=90, height=30,
                              fg_color="#81b3d0", hover_color="#5f9bc1",
                              command=lambda uid=u.id_user: self._valider_compte(uid)
                              ).place(relx=0.78, rely=0.5, anchor="center")
                ctk.CTkButton(row, text="❌ Rejeter", width=90, height=30,
                              fg_color="#d0b4c0", hover_color="#b0949a",
                              command=lambda uid=u.id_user: self._rejeter_compte(uid)
                              ).place(relx=0.92, rely=0.5, anchor="center")

    def _valider_compte(self, user_id):
        Utilisateur.valider_compte(user_id, "VALIDE")
        messagebox.showinfo("Succès", "Compte validé !")
        self._page_dashboard()

    def _rejeter_compte(self, user_id):
        Utilisateur.valider_compte(user_id, "REJETE")
        messagebox.showinfo("Info", "Compte rejeté.")
        self._page_dashboard()

    # ── UTILISATEURS ─────────────────────────────────────
    def _page_utilisateurs(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(top, text="Gestion des Utilisateurs",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(side="left")
        ctk.CTkButton(top, text="➕ Ajouter", width=120,
                      fg_color="#81b3d0", hover_color="#5f9bc1",
                      command=self._dialog_ajouter_user).pack(side="right")

        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)

        header_row = ctk.CTkFrame(scroll, fg_color="#bbdefb", height=36)
        header_row.pack(fill="x")
        header_row.pack_propagate(False)
        for h, w in [("Nom complet", 200), ("Email", 220),
                     ("Rôle", 180), ("Statut", 120), ("Actions", 150)]:
            ctk.CTkLabel(header_row, text=h, width=w,
                         font=ctk.CTkFont(family="Bahnschrift", size=12, weight="bold"),
                         text_color="#0d47a1").pack(side="left", padx=5)

        role_map = {
            "CHEF_DEPARTEMENT":  "Chef Dépt.",
            "ENSEIGNANT":        "Enseignant",
            "RESPONSABLE_CLASSE": "Resp. Classe"
        }
        statut_map = {
            "VALIDE":     ("✅ Actif",      "#81b3d0"),
            "EN_ATTENTE": ("⏳ En attente", "#a0b8d8"),
            "REJETE":     ("❌ Rejeté",     "#d0b4c0"),
        }

        for u in Utilisateur.get_tous():
            row = ctk.CTkFrame(scroll, height=44, corner_radius=6)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(row, text=u.nom_complet, width=200,
                         font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=u.email, width=220,
                         font=ctk.CTkFont(family="Bahnschrift", size=11),
                         text_color="#4a4a4a").pack(side="left", padx=5)
            ctk.CTkLabel(row, text=role_map.get(u.role, u.role), width=180,
                         font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=5)

            statut_text, statut_color = statut_map.get(u.statut, (u.statut, "#0d47a1"))
            ctk.CTkLabel(row, text=statut_text, width=120,
                         text_color=statut_color,
                         font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=5)

            if u.statut == "EN_ATTENTE":
                ctk.CTkButton(row, text="Valider", width=70, height=28,
                              fg_color="#81b3d0",
                              command=lambda uid=u.id_user: [
                                  Utilisateur.valider_compte(uid, "VALIDE"),
                                  self._page_utilisateurs()
                              ]).pack(side="left", padx=2)

            ctk.CTkButton(row, text="🗑", width=35, height=28,
                          fg_color="#d0b4c0",
                          command=lambda uid=u.id_user: self._supprimer_user(uid)
                          ).pack(side="left", padx=2)

    def _dialog_ajouter_user(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Ajouter un utilisateur")
        dlg.geometry("400x450")
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Nouvel Utilisateur",
                     font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(pady=15)

        fields = {}
        for label, key, ph, secret in [
            ("Nom",          "nom",    "Nom de famille", False),
            ("Prénom",       "prenom", "Prénom",          False),
            ("Email",        "email",  "email@esitec.sn", False),
            ("Mot de passe", "mdp",    "Mot de passe",    True),
        ]:
            ctk.CTkLabel(dlg, text=label, font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
            e = ctk.CTkEntry(dlg, placeholder_text=ph, height=38,
                             show="•" if secret else "")
            e.pack(fill="x", padx=20, pady=(2, 10))
            fields[key] = e

        ctk.CTkLabel(dlg, text="Rôle", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        role_var = ctk.StringVar(value="ENSEIGNANT")
        ctk.CTkOptionMenu(dlg,
                          values=["ENSEIGNANT", "RESPONSABLE_CLASSE", "CHEF_DEPARTEMENT"],
                          variable=role_var).pack(fill="x", padx=20, pady=(2, 15))

        msg = ctk.CTkLabel(dlg, text="", text_color="#d32f2f", font=ctk.CTkFont(family="Bahnschrift"))
        msg.pack()

        def sauvegarder():
            nom    = fields["nom"].get().strip()
            prenom = fields["prenom"].get().strip()
            email  = fields["email"].get().strip()
            mdp    = fields["mdp"].get().strip()
            role   = role_var.get()

            if not all([nom, prenom, email, mdp]):
                msg.configure(text="⚠ Tous les champs sont requis.")
                return

            if Utilisateur.creer(nom, prenom, email, mdp, role):
                # Auto-valider le compte créé par le chef
                conn = get_connection()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE utilisateurs SET statut='VALIDE' WHERE email=%s",
                        (email,)
                    )
                    conn.commit()
                    cursor.close()
                    conn.close()
                messagebox.showinfo("Succès", "Utilisateur créé !")
                dlg.destroy()
                self._page_utilisateurs()
            else:
                msg.configure(text="❌ Erreur : email déjà utilisé.")

        ctk.CTkButton(dlg, text="Créer l'utilisateur",
                      fg_color="#81b3d0",
                      command=sauvegarder).pack(fill="x", padx=20, pady=5)

    def _supprimer_user(self, user_id):
        if messagebox.askyesno("Confirmation", "Supprimer cet utilisateur ?"):
            Utilisateur.supprimer(user_id)
            self._page_utilisateurs()

    # ── CLASSES ───────────────────────────────────────────
    def _page_classes(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(top, text="Gestion des Classes",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(side="left")
        ctk.CTkButton(top, text="➕ Classe", width=110,
                      fg_color="#81b3d0",
                      command=self._dialog_ajouter_classe).pack(side="right", padx=5)

        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)

        for c in Classe.get_toutes():
            row = ctk.CTkFrame(scroll, height=52, corner_radius=8)
            row.pack(fill="x", pady=3)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"  🏫 {c.nom_classe}",
                         font=ctk.CTkFont(family="Bahnschrift", size=13, weight="bold")).pack(side="left")
            ctk.CTkLabel(row,
                         text=f"Filière: {c.filiere or 'N/A'}  |  Responsable: {c.responsable_nom or 'Non assigné'}",
                         font=ctk.CTkFont(family="Bahnschrift", size=11),
                         text_color="#4a4a4a").pack(side="left", padx=15)
            ctk.CTkButton(row, text="🗑", width=35, height=28,
                          fg_color="#d0b4c0",
                          command=lambda cid=c.id_classe: [
                              Classe.supprimer(cid),
                              self._page_classes()
                          ]).pack(side="right", padx=10)

    def _dialog_ajouter_classe(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Ajouter une classe")
        dlg.geometry("380x300")
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Nouvelle Classe",
                     font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(pady=15)

        ctk.CTkLabel(dlg, text="Nom de la classe", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        nom_e = ctk.CTkEntry(dlg, placeholder_text="ex: Licence 3 Info", height=38)
        nom_e.pack(fill="x", padx=20, pady=(2, 12))

        ctk.CTkLabel(dlg, text="Filière", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        filiere_e = ctk.CTkEntry(dlg, placeholder_text="ex: Informatique", height=38)
        filiere_e.pack(fill="x", padx=20, pady=(2, 12))

        responsables = Utilisateur.get_tous(role="RESPONSABLE_CLASSE", statut="VALIDE")
        ctk.CTkLabel(dlg, text="Responsable", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        resp_vals = {"Aucun": None}
        resp_vals.update({u.nom_complet: u.id_user for u in responsables})
        resp_var = ctk.StringVar(value="Aucun")
        ctk.CTkOptionMenu(dlg, values=list(resp_vals.keys()),
                          variable=resp_var).pack(fill="x", padx=20, pady=(2, 15))

        def sauvegarder():
            nom = nom_e.get().strip()
            if not nom:
                return
            rid = resp_vals.get(resp_var.get())
            Classe.creer(nom, filiere_e.get().strip(), rid)
            dlg.destroy()
            self._page_classes()

        ctk.CTkButton(dlg, text="Créer", fg_color="#81b3d0",
                      command=sauvegarder).pack(fill="x", padx=20)

    # ── COURS ─────────────────────────────────────────────
    def _page_cours(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(top, text="Gestion des Cours",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(side="left")
        ctk.CTkButton(top, text="➕ Ajouter", width=120,
                      fg_color="#81b3d0",
                      command=self._dialog_ajouter_cours).pack(side="right")

        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)

        for c in Cours.get_tous():
            row = ctk.CTkFrame(scroll, height=52, corner_radius=8)
            row.pack(fill="x", pady=3)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"  📖 {c.intitule}",
                         font=ctk.CTkFont(family="Bahnschrift", size=13, weight="bold")).pack(side="left")
            ctk.CTkLabel(row,
                         text=f"Enseignant: {c.enseignant_nom or 'N/A'}  |  Classe: {c.classe_nom or 'N/A'}  |  {c.volume_horaire}h",
                         font=ctk.CTkFont(family="Bahnschrift", size=11),
                         text_color="#4a4a4a").pack(side="left", padx=15)
            ctk.CTkButton(row, text="🗑", width=35, height=28,
                          fg_color="#d0b4c0",
                          command=lambda cid=c.id_cours: [
                              Cours.supprimer(cid),
                              self._page_cours()
                          ]).pack(side="right", padx=10)

    def _dialog_ajouter_cours(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Ajouter un cours")
        dlg.geometry("400x360")
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Nouveau Cours",
                     font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(pady=15)

        ctk.CTkLabel(dlg, text="Intitulé du cours", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        intitule_e = ctk.CTkEntry(dlg, placeholder_text="ex: Algorithmique", height=38)
        intitule_e.pack(fill="x", padx=20, pady=(2, 10))

        ctk.CTkLabel(dlg, text="Volume horaire (h)", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        vol_e = ctk.CTkEntry(dlg, placeholder_text="ex: 30", height=38)
        vol_e.pack(fill="x", padx=20, pady=(2, 10))

        enseignants = Utilisateur.get_tous(role="ENSEIGNANT", statut="VALIDE")
        ctk.CTkLabel(dlg, text="Enseignant", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        ens_vals = {u.nom_complet: u.id_user for u in enseignants}
        ens_var = ctk.StringVar(value=list(ens_vals.keys())[0] if ens_vals else "")
        ctk.CTkOptionMenu(dlg, values=list(ens_vals.keys()) or ["Aucun"],
                          variable=ens_var).pack(fill="x", padx=20, pady=(2, 10))

        classes = Classe.get_toutes()
        ctk.CTkLabel(dlg, text="Classe", font=ctk.CTkFont(family="Bahnschrift")).pack(anchor="w", padx=20)
        cls_vals = {c.nom_classe: c.id_classe for c in classes}
        cls_var = ctk.StringVar(value=list(cls_vals.keys())[0] if cls_vals else "")
        ctk.CTkOptionMenu(dlg, values=list(cls_vals.keys()) or ["Aucune"],
                          variable=cls_var).pack(fill="x", padx=20, pady=(2, 15))

        msg = ctk.CTkLabel(dlg, text="", text_color="#d32f2f", font=ctk.CTkFont(family="Bahnschrift"))
        msg.pack()

        def sauvegarder():
            intitule = intitule_e.get().strip()
            vol      = vol_e.get().strip()
            if not intitule or not vol:
                msg.configure(text="⚠ Champs obligatoires manquants.")
                return
            eid = ens_vals.get(ens_var.get())
            cid = cls_vals.get(cls_var.get())
            Cours.creer(intitule, int(vol), eid, cid)
            dlg.destroy()
            self._page_cours()

        ctk.CTkButton(dlg, text="Créer", fg_color="#81b3d0",
                      command=sauvegarder).pack(fill="x", padx=20)

    # ── SÉANCES ───────────────────────────────────────────
    def _page_seances(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Toutes les Séances",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 15))

        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)

        seances = Seance.get_toutes()
        if not seances:
            ctk.CTkLabel(scroll, text="Aucune séance enregistrée.",
                         text_color="gray").pack(pady=20)
            return

        header_row = ctk.CTkFrame(scroll, fg_color="#bbdefb", height=36)
        header_row.pack(fill="x")
        header_row.pack_propagate(False)
        for h, w in [("Date", 100), ("Cours", 200),
                     ("Enseignant", 180), ("Durée", 80), ("Statut", 130)]:
            ctk.CTkLabel(header_row, text=h, width=w,
                         font=ctk.CTkFont(family="Bahnschrift", size=12, weight="bold"),
                         text_color="#0d47a1").pack(side="left", padx=8)

        statut_colors  = {"VALIDEE": "#81b3d0", "REJETEE": "#d0b4c0", "EN_ATTENTE": "#a0b8d8"}
        statut_labels  = {"VALIDEE": "✅ Validée", "REJETEE": "❌ Rejetée", "EN_ATTENTE": "⏳ En attente"}

        for s in seances:
            row = ctk.CTkFrame(scroll, height=44, corner_radius=6)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)
            date_str  = s.date_seance.strftime("%d/%m/%Y") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)
            heure_str = str(s.heure_debut)[:5] if s.heure_debut else ""
            ctk.CTkLabel(row, text=date_str,         width=100, font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=8)
            ctk.CTkLabel(row, text=s.cours_intitule[:25], width=200, font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=8)
            ctk.CTkLabel(row, text=s.enseignant_nom, width=180, font=ctk.CTkFont(family="Bahnschrift", size=11), text_color="#4a4a4a").pack(side="left", padx=8)
            ctk.CTkLabel(row, text=f"{s.duree} min",  width=80,  font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=8)
            ctk.CTkLabel(row, text=statut_labels.get(s.statut, s.statut), width=130,
                         text_color=statut_colors.get(s.statut, "#0d47a1"),
                         font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="left", padx=8)

    # ── EXPORT ────────────────────────────────────────────
    def _page_export(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Exporter les Fiches de Suivi",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 30))

        for label, fmt, color, cmd in [
            ("📄 Export PDF",   "PDF",   "#d0b4c0", self._export_pdf),
            ("📊 Export Excel", "Excel", "#81b3d0", self._export_excel),
        ]:
            card = ctk.CTkFrame(frame, corner_radius=12)
            card.pack(fill="x", pady=10)
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
            ctk.CTkButton(card, text=f"Générer {fmt}", width=160,
                          fg_color=color,
                          command=cmd).pack(anchor="w", padx=20, pady=(0, 15))

    def _export_pdf(self):
        from Utils.export import exporter_pdf
        chemin = filedialog.asksaveasfilename(defaultextension=".pdf",
                                              filetypes=[("PDF", "*.pdf")])
        if chemin:
            seances = Seance.get_toutes()
            exporter_pdf(seances, chemin=chemin)
            messagebox.showinfo("Succès", f"PDF généré :\n{chemin}")

    def _export_excel(self):
        from Utils.export import exporter_excel
        chemin = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                              filetypes=[("Excel", "*.xlsx")])
        if chemin:
            seances = Seance.get_toutes()
            exporter_excel(seances, chemin=chemin)
            messagebox.showinfo("Succès", f"Excel généré :\n{chemin}")

    # ── DÉCONNEXION ───────────────────────────────────────
    def _logout(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter ?"):
            self.destroy()
            self.on_logout()






