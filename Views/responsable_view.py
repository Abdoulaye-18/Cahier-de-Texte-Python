import customtkinter as ctk
from tkinter import messagebox, filedialog, simpledialog
from Models.seances import Seance
from Models.cours import Cours
from Models.classes import Classe


class ResponsableView(ctk.CTk):
    def __init__(self, user, on_logout):
        super().__init__()
        self.user = user
        self.on_logout = on_logout

        self.title(f"Responsable de Classe - {self.user.nom_complet}")
        self.geometry("1000x680")
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self._build_ui()
        self._center_window()

    def _center_window(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 1000) // 2
        y = (self.winfo_screenheight() - 680) // 2
        self.geometry(f"1000x680+{x}+{y}")

    def _build_ui(self):
        # ── Sidebar ───────────────────────────────────────
        sidebar = ctk.CTkFrame(self, width=210, corner_radius=0, fg_color="#f3e5f5")
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="📚 ESITEC",
                     font=ctk.CTkFont(family="Bahnschrift", size=18, weight="bold"),
                     text_color="#4a148c").pack(pady=(25, 5))
        ctk.CTkLabel(sidebar, text="Resp. de Classe",
                     font=ctk.CTkFont(family="Bahnschrift", size=11),
                     text_color="#6a1b9a").pack()
        ctk.CTkLabel(sidebar, text=self.user.nom_complet,
                     font=ctk.CTkFont(family="Bahnschrift", size=12, weight="bold"),
                     text_color="#4a148c").pack(pady=(10, 20))

        nav_items = [
            ("📊", "Tableau de bord", "dashboard"),
            ("📋", "Cahier de texte", "cahier"),
            ("✅", "Validation",      "validation"),
            ("📄", "Exporter",        "export"),
        ]
        for icon, label, key in nav_items:
            ctk.CTkButton(sidebar,
                          text=f"{icon}  {label}",
                          anchor="w", height=40,
                          font=ctk.CTkFont(family="Bahnschrift", size=13),
                          fg_color="transparent",
                          hover_color="#e1bee7",
                          text_color="#4a148c",
                          command=lambda k=key: self._show_page(k)
                          ).pack(fill="x", padx=10, pady=3)

        ctk.CTkButton(sidebar,
                      text="🚪  Déconnexion",
                      anchor="w", height=40,
                      font=ctk.CTkFont(family="Bahnschrift", size=13),
                      fg_color="transparent",
                      hover_color="#ffcccc",
                      text_color="#c62828",
                      command=self._logout
                      ).pack(fill="x", padx=10, pady=3, side="bottom")

        self.main_area = ctk.CTkFrame(self, corner_radius=0)
        self.main_area.pack(side="right", fill="both", expand=True)

        self._show_page("dashboard")

    def _show_page(self, page):
        for w in self.main_area.winfo_children():
            w.destroy()
        pages = {
            "dashboard":  self._page_dashboard,
            "cahier":     self._page_cahier,
            "validation": self._page_validation,
            "export":     self._page_export,
        }
        if page in pages:
            pages[page]()

    def _get_mes_classes(self):
        return Classe.get_par_responsable(self.user.id_user)

    # ── TABLEAU DE BORD ───────────────────────────────────
    def _page_dashboard(self):
        frame = ctk.CTkScrollableFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Tableau de Bord",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 20))

        classes = self._get_mes_classes()
        if not classes:
            ctk.CTkLabel(frame,
                         text="⚠ Aucune classe assignée. Contactez le chef de département.",
                         text_color="#f59e0b").pack(pady=20)
            return

        for cls in classes:
            seances    = Seance.get_par_classe(cls.id_classe)
            total      = len(seances)
            validees   = sum(1 for s in seances if s.statut == "VALIDEE")
            en_attente = sum(1 for s in seances if s.statut == "EN_ATTENTE")
            rejetees   = sum(1 for s in seances if s.statut == "REJETEE")
            total_h    = sum(s.duree for s in seances if s.statut == "VALIDEE") // 60

            cls_card = ctk.CTkFrame(frame, corner_radius=12)
            cls_card.pack(fill="x", pady=8)

            ctk.CTkLabel(cls_card, text=f"  🏫 {cls.nom_classe}",
                         font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")
                         ).pack(anchor="w", padx=15, pady=(12, 8))

            stats_row = ctk.CTkFrame(cls_card, fg_color="transparent")
            stats_row.pack(fill="x", padx=15, pady=(0, 12))

            for label, val, color in [
                ("Total séances", total,      "#81b3d0"),
                ("Validées",      validees,   "#81b3d0"),
                ("En attente",    en_attente, "#a0b8d8"),
                ("Rejetées",      rejetees,   "#d0b4c0"),
                ("Heures val.",   f"{total_h}h", "#81b3d0"),
            ]:
                mini = ctk.CTkFrame(stats_row, fg_color=color,
                                    corner_radius=8, width=110, height=65)
                mini.pack(side="left", padx=5)
                mini.pack_propagate(False)
                ctk.CTkLabel(mini, text=str(val),
                             font=ctk.CTkFont(family="Bahnschrift", size=20, weight="bold"),
                             text_color="white").place(relx=0.5, rely=0.35, anchor="center")
                ctk.CTkLabel(mini, text=label,
                             font=ctk.CTkFont(family="Bahnschrift", size=10),
                             text_color="white").place(relx=0.5, rely=0.72, anchor="center")

            # Barre progression
            cours_liste = Cours.get_par_classe(cls.id_classe)
            vol_total   = sum(c.volume_horaire for c in cours_liste)
            if vol_total > 0:
                progress = min(total_h / vol_total, 1.0)
                ctk.CTkLabel(cls_card,
                             text=f"  📈 Avancement : {total_h}h / {vol_total}h ({int(progress * 100)}%)",
                             font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(anchor="w", padx=15)
                bar = ctk.CTkProgressBar(cls_card)
                bar.set(progress)
                bar.pack(fill="x", padx=15, pady=(4, 12))

    # ── CAHIER DE TEXTE ───────────────────────────────────
    def _page_cahier(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Cahier de Texte",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 15))

        classes = self._get_mes_classes()
        if not classes:
            ctk.CTkLabel(frame, text="Aucune classe assignée.",
                         text_color="gray").pack()
            return

        tabview = ctk.CTkTabview(frame)
        tabview.pack(fill="both", expand=True)

        for cls in classes:
            tab    = tabview.add(cls.nom_classe)
            scroll = ctk.CTkScrollableFrame(tab)
            scroll.pack(fill="both", expand=True)

            seances = Seance.get_par_classe(cls.id_classe)
            if not seances:
                ctk.CTkLabel(scroll, text="Aucune séance.",
                             text_color="gray").pack(pady=20)
                continue

            statut_colors = {"VALIDEE": "#16a34a", "REJETEE": "#dc2626", "EN_ATTENTE": "#d97706"}
            statut_labels = {"VALIDEE": "✅ Validée", "REJETEE": "❌ Rejetée", "EN_ATTENTE": "⏳ En attente"}

            for s in seances:
                card = ctk.CTkFrame(scroll, corner_radius=10)
                card.pack(fill="x", pady=5)

                top = ctk.CTkFrame(card, fg_color="transparent")
                top.pack(fill="x", padx=15, pady=(10, 4))

                date_str  = s.date_seance.strftime("%d/%m/%Y") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)
                heure_str = str(s.heure_debut)[:5] if s.heure_debut else ""

                ctk.CTkLabel(top,
                             text=f"📖 {s.cours_intitule}  —  👤 {s.enseignant_nom}",
                             font=ctk.CTkFont(family="Bahnschrift", size=13, weight="bold")).pack(side="left")
                ctk.CTkLabel(top,
                             text=statut_labels.get(s.statut, s.statut),
                             text_color=statut_colors.get(s.statut, "white"),
                             font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="right")

                ctk.CTkLabel(card,
                             text=f"  📅 {date_str}  🕐 {heure_str}  ⏱ {s.duree} min",
                             font=ctk.CTkFont(family="Bahnschrift", size=11),
                             text_color="gray").pack(anchor="w", padx=15)
                ctk.CTkLabel(card,
                             text=f"  📝 {s.contenu[:100]}{'...' if len(s.contenu) > 100 else ''}",
                             font=ctk.CTkFont(family="Bahnschrift", size=11)).pack(anchor="w", padx=15, pady=(3, 10))

    # ── VALIDATION ────────────────────────────────────────
    def _page_validation(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Validation des Séances",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 15))

        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)

        classes = self._get_mes_classes()
        pending = []
        for cls in classes:
            seances = Seance.get_par_classe(cls.id_classe)
            pending.extend([s for s in seances if s.statut == "EN_ATTENTE"])

        if not pending:
            ctk.CTkLabel(scroll,
                         text="✅ Aucune séance en attente de validation.",
                         text_color="#81b3d0").pack(pady=20)
            return

        ctk.CTkLabel(scroll, text=f"{len(pending)} séance(s) en attente",
                     font=ctk.CTkFont(family="Bahnschrift", size=14),
                     text_color="#a0b8d8").pack(anchor="w", pady=(0, 10))

        for s in pending:
            card = ctk.CTkFrame(scroll, corner_radius=10)
            card.pack(fill="x", pady=6)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=15, pady=(12, 4))

            date_str = s.date_seance.strftime("%d/%m/%Y") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)

            ctk.CTkLabel(top,
                         text=f"📖 {s.cours_intitule}  —  👤 {s.enseignant_nom}",
                         font=ctk.CTkFont(family="Bahnschrift", size=13, weight="bold")).pack(side="left")
            ctk.CTkLabel(top,
                         text=f"📅 {date_str}  ⏱ {s.duree} min",
                         font=ctk.CTkFont(family="Bahnschrift", size=11),
                         text_color="gray").pack(side="right")

            ctk.CTkLabel(card,
                         text=f"  📝 {s.contenu[:120]}{'...' if len(s.contenu) > 120 else ''}",
                         font=ctk.CTkFont(family="Bahnschrift", size=11)).pack(anchor="w", padx=15, pady=(0, 10))

            btn_row = ctk.CTkFrame(card, fg_color="transparent")
            btn_row.pack(fill="x", padx=15, pady=(0, 12))

            ctk.CTkButton(btn_row, text="✅ Valider", width=120, height=32,
                          fg_color="#16a34a", hover_color="#15803d",
                          command=lambda sid=s.id_seance: self._valider(sid)
                          ).pack(side="left", padx=5)
            ctk.CTkButton(btn_row, text="❌ Rejeter", width=120, height=32,
                          fg_color="#dc2626", hover_color="#b91c1c",
                          command=lambda sid=s.id_seance: self._rejeter(sid)
                          ).pack(side="left", padx=5)

    def _valider(self, id_seance):
        Seance.valider(id_seance)
        messagebox.showinfo("Succès", "✅ Séance validée !")
        self._page_validation()

    def _rejeter(self, id_seance):
        commentaire = simpledialog.askstring(
            "Motif de rejet", "Entrez le motif du rejet :", parent=self
        )
        if commentaire is not None:
            Seance.rejeter(id_seance, commentaire)
            messagebox.showinfo("Info", "❌ Séance rejetée.")
            self._page_validation()

    # ── EXPORT ────────────────────────────────────────────
    def _page_export(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Exporter le Cahier de Texte",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 30))

        for label, fmt, color, cmd in [
            ("📄 Export PDF",   "PDF",   "#d0b4c0", self._export_pdf),
            ("📊 Export Excel", "Excel", "#81b3d0", self._export_excel),
        ]:
            card = ctk.CTkFrame(frame, corner_radius=12)
            card.pack(fill="x", pady=10)
            ctk.CTkLabel(card, text=label,
                         font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(anchor="w", padx=20, pady=(15, 5))
            ctk.CTkButton(card, text=f"Générer {fmt}", width=150,
                          fg_color=color,
                          command=cmd).pack(anchor="w", padx=20, pady=(0, 15))

    def _export_pdf(self):
        from Utils.export import exporter_pdf
        chemin = filedialog.asksaveasfilename(defaultextension=".pdf",
                                              filetypes=[("PDF", "*.pdf")])
        if chemin:
            classes = self._get_mes_classes()
            all_seances = []
            for cls in classes:
                all_seances.extend(Seance.get_par_classe(cls.id_classe))
            exporter_pdf(all_seances, chemin=chemin)
            messagebox.showinfo("Succès", f"PDF généré :\n{chemin}")

    def _export_excel(self):
        from Utils.export import exporter_excel
        chemin = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                              filetypes=[("Excel", "*.xlsx")])
        if chemin:
            classes = self._get_mes_classes()
            all_seances = []
            for cls in classes:
                all_seances.extend(Seance.get_par_classe(cls.id_classe))
            exporter_excel(all_seances, chemin=chemin)
            messagebox.showinfo("Succès", f"Excel généré :\n{chemin}")

    # ── DÉCONNEXION ───────────────────────────────────────
    def _logout(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter ?"):
            self.destroy()
            self.on_logout()






