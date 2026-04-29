import customtkinter as ctk
from tkinter import messagebox, filedialog
from Models.cours import Cours
from Models.seances import Seance
from datetime import date


class EnseignantView(ctk.CTk):
    def __init__(self, user, on_logout):
        super().__init__()
        self.user = user
        self.on_logout = on_logout

        self.title(f"Enseignant - {self.user.nom_complet}")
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
        sidebar = ctk.CTkFrame(self, width=210, corner_radius=0, fg_color="#e8f5e9")
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="📚 ESITEC",
                     font=ctk.CTkFont(family="Bahnschrift", size=18, weight="bold"),
                     text_color="#1b5e20").pack(pady=(25, 5))
        ctk.CTkLabel(sidebar, text="Espace Enseignant",
                     font=ctk.CTkFont(family="Bahnschrift", size=11),
                     text_color="#2e7d32").pack()
        ctk.CTkLabel(sidebar, text=self.user.nom_complet,
                     font=ctk.CTkFont(family="Bahnschrift", size=12, weight="bold"),
                     text_color="#1b5e20").pack(pady=(10, 20))

        nav_items = [
            ("📖", "Mes Cours",      "cours"),
            ("➕", "Ajouter Séance", "ajouter"),
            ("📋", "Historique",     "historique"),
            ("📄", "Exporter",       "export"),
        ]
        for icon, label, key in nav_items:
            ctk.CTkButton(sidebar,
                          text=f"{icon}  {label}",
                          anchor="w", height=40,
                          font=ctk.CTkFont(family="Bahnschrift", size=13),
                          fg_color="transparent",
                          hover_color="#c8e6c9",
                          text_color="#1b5e20",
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

        self._show_page("cours")

    def _show_page(self, page):
        for w in self.main_area.winfo_children():
            w.destroy()
        pages = {
            "cours":      self._page_cours,
            "ajouter":    self._page_ajouter_seance,
            "historique": self._page_historique,
            "export":     self._page_export,
        }
        if page in pages:
            pages[page]()

    # ── MES COURS ─────────────────────────────────────────
    def _page_cours(self):
        frame = ctk.CTkScrollableFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Mes Cours Assignés",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 20))

        cours_list = Cours.get_par_enseignant(self.user.id_user)
        if not cours_list:
            ctk.CTkLabel(frame, text="Aucun cours assigné pour le moment.",
                         text_color="gray").pack(pady=20)
            return

        for c in cours_list:
            card = ctk.CTkFrame(frame, corner_radius=12, height=80)
            card.pack(fill="x", pady=6)
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=f"  📖 {c.intitule}",
                         font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold")
                         ).place(relx=0.02, rely=0.3, anchor="w")
            ctk.CTkLabel(card,
                         text=f"  Classe: {c.classe_nom or 'N/A'}  |  Volume horaire: {c.volume_horaire}h",
                         font=ctk.CTkFont(family="Bahnschrift", size=11),
                         text_color="#4a4a4a"
                         ).place(relx=0.02, rely=0.7, anchor="w")
            ctk.CTkButton(card, text="➕ Ajouter une séance",
                          width=170, height=32,
                          fg_color="#81b3d0", hover_color="#5f9bc1",
                          command=lambda cid=c.id_cours: self._page_ajouter_seance(cid)
                          ).place(relx=0.97, rely=0.5, anchor="e")

    # ── AJOUTER SÉANCE ────────────────────────────────────
    def _page_ajouter_seance(self, cours_id=None):
        frame = ctk.CTkScrollableFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Ajouter une Séance",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 20))

        cours_list = Cours.get_par_enseignant(self.user.id_user)
        if not cours_list:
            ctk.CTkLabel(frame, text="⚠ Aucun cours assigné.",
                         text_color="#f59e0b").pack()
            return

        # Cours
        ctk.CTkLabel(frame, text="Cours *",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        cours_vals = {c.intitule: c.id_cours for c in cours_list}
        default = next((c.intitule for c in cours_list if c.id_cours == cours_id),
                       list(cours_vals.keys())[0])
        cours_var = ctk.StringVar(value=default)
        ctk.CTkOptionMenu(frame, values=list(cours_vals.keys()),
                          variable=cours_var, height=40
                          ).pack(fill="x", pady=(4, 12))

        # Date
        ctk.CTkLabel(frame, text="Date de la séance * (AAAA-MM-JJ)",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        date_e = ctk.CTkEntry(frame, placeholder_text=str(date.today()), height=40)
        date_e.insert(0, str(date.today()))
        date_e.pack(fill="x", pady=(4, 12))

        # Heure
        ctk.CTkLabel(frame, text="Heure de début * (HH:MM)",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        heure_e = ctk.CTkEntry(frame, placeholder_text="08:00", height=40)
        heure_e.pack(fill="x", pady=(4, 12))

        # Durée
        ctk.CTkLabel(frame, text="Durée (minutes) *",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        duree_e = ctk.CTkEntry(frame, placeholder_text="90", height=40)
        duree_e.pack(fill="x", pady=(4, 12))

        # Contenu
        ctk.CTkLabel(frame, text="Contenu du cours *",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        contenu_tb = ctk.CTkTextbox(frame, height=100)
        contenu_tb.pack(fill="x", pady=(4, 12))

        # Observations
        ctk.CTkLabel(frame, text="Observations",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        obs_tb = ctk.CTkTextbox(frame, height=70)
        obs_tb.pack(fill="x", pady=(4, 15))

        msg = ctk.CTkLabel(frame, text="", text_color="#d32f2f", font=ctk.CTkFont(family="Bahnschrift"))
        msg.pack()

        def sauvegarder():
            cid     = cours_vals.get(cours_var.get())
            d       = date_e.get().strip()
            h       = heure_e.get().strip()
            dur     = duree_e.get().strip()
            contenu = contenu_tb.get("1.0", "end").strip()
            obs     = obs_tb.get("1.0", "end").strip()

            if not all([cid, d, h, dur, contenu]):
                msg.configure(text="⚠ Tous les champs obligatoires (*) doivent être remplis.")
                return
            try:
                int(dur)
            except ValueError:
                msg.configure(text="⚠ La durée doit être un nombre entier.")
                return

            if Seance.creer(cid, self.user.id_user, d, h, int(dur), contenu, obs):
                messagebox.showinfo("Succès", "✅ Séance ajoutée avec succès !")
                self._show_page("historique")
            else:
                msg.configure(text="❌ Erreur lors de l'enregistrement.")

        ctk.CTkButton(frame, text="✅ Enregistrer la séance",
                      height=44,
                      font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
                      fg_color="#81b3d0", hover_color="#5f9bc1",
                      command=sauvegarder).pack(fill="x", pady=5)

    # ── HISTORIQUE ────────────────────────────────────────
    def _page_historique(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Historique de mes Séances",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 15))

        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)

        seances = Seance.get_par_enseignant(self.user.id_user)
        if not seances:
            ctk.CTkLabel(scroll, text="Aucune séance enregistrée.",
                         text_color="gray").pack(pady=20)
            return

        statut_colors = {"VALIDEE": "#16a34a", "REJETEE": "#dc2626", "EN_ATTENTE": "#d97706"}
        statut_labels = {"VALIDEE": "✅ Validée", "REJETEE": "❌ Rejetée", "EN_ATTENTE": "⏳ En attente"}

        for s in seances:
            card = ctk.CTkFrame(scroll, corner_radius=10)
            card.pack(fill="x", pady=5)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=15, pady=(10, 4))

            date_str  = s.date_seance.strftime("%d/%m/%Y") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)
            heure_str = str(s.heure_debut)[:5] if s.heure_debut else ""

            ctk.CTkLabel(top, text=f"📖 {s.cours_intitule}",
                         font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold")).pack(side="left")
            ctk.CTkLabel(top,
                         text=statut_labels.get(s.statut, s.statut),
                         text_color=statut_colors.get(s.statut, "white"),
                         font=ctk.CTkFont(family="Bahnschrift", size=12)).pack(side="right")

            ctk.CTkLabel(card,
                         text=f"  📅 {date_str}  🕐 {heure_str}  ⏱ {s.duree} min",
                         font=ctk.CTkFont(family="Bahnschrift", size=11),
                         text_color="gray").pack(anchor="w", padx=15)
            ctk.CTkLabel(card,
                         text=f"  📝 {s.contenu[:80]}{'...' if len(s.contenu) > 80 else ''}",
                         font=ctk.CTkFont(family="Bahnschrift", size=11)).pack(anchor="w", padx=15, pady=(3, 0))

            if s.statut == "REJETEE" and s.commentaire_rejet:
                ctk.CTkLabel(card,
                             text=f"  💬 Motif rejet: {s.commentaire_rejet}",
                             text_color="#f87171",
                             font=ctk.CTkFont(family="Bahnschrift", size=11)).pack(anchor="w", padx=15)

            if s.statut == "EN_ATTENTE":
                ctk.CTkButton(card, text="✏ Modifier",
                              width=100, height=28,
                              fg_color="#d97706",
                              command=lambda sid=s.id_seance: self._dialog_modifier(sid)
                              ).pack(anchor="e", padx=15, pady=(5, 10))
            else:
                ctk.CTkFrame(card, height=10, fg_color="transparent").pack()

    def _dialog_modifier(self, id_seance):
        seances = Seance.get_par_enseignant(self.user.id_user)
        s = next((x for x in seances if x.id_seance == id_seance), None)
        if not s:
            return

        dlg = ctk.CTkToplevel(self)
        dlg.title("Modifier la séance")
        dlg.geometry("420x460")
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Modifier la Séance",
                     font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold")).pack(pady=15)

        date_str  = s.date_seance.strftime("%Y-%m-%d") if hasattr(s.date_seance, 'strftime') else str(s.date_seance)
        heure_str = str(s.heure_debut)[:5] if s.heure_debut else ""

        fields = {}
        for label, key, val in [
            ("Date (AAAA-MM-JJ)", "date",  date_str),
            ("Heure (HH:MM)",     "heure", heure_str),
            ("Durée (min)",       "duree", str(s.duree)),
        ]:
            ctk.CTkLabel(dlg, text=label).pack(anchor="w", padx=20)
            e = ctk.CTkEntry(dlg, height=38)
            e.insert(0, val)
            e.pack(fill="x", padx=20, pady=(2, 10))
            fields[key] = e

        ctk.CTkLabel(dlg, text="Contenu").pack(anchor="w", padx=20)
        contenu_tb = ctk.CTkTextbox(dlg, height=80)
        contenu_tb.insert("1.0", s.contenu)
        contenu_tb.pack(fill="x", padx=20, pady=(2, 10))

        ctk.CTkLabel(dlg, text="Observations").pack(anchor="w", padx=20)
        obs_tb = ctk.CTkTextbox(dlg, height=60)
        obs_tb.insert("1.0", s.observations or "")
        obs_tb.pack(fill="x", padx=20, pady=(2, 15))

        def sauvegarder():
            Seance.modifier(
                id_seance,
                fields["date"].get(),
                fields["heure"].get(),
                int(fields["duree"].get()),
                contenu_tb.get("1.0", "end").strip(),
                obs_tb.get("1.0", "end").strip()
            )
            messagebox.showinfo("Succès", "Séance modifiée !")
            dlg.destroy()
            self._page_historique()

        ctk.CTkButton(dlg, text="Enregistrer",
                      fg_color="#d97706",
                      command=sauvegarder).pack(fill="x", padx=20)

    # ── EXPORT ────────────────────────────────────────────
    def _page_export(self):
        frame = ctk.CTkFrame(self.main_area)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frame, text="Exporter mes Fiches",
                     font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold")).pack(anchor="w", pady=(0, 30))

        for label, fmt, color, cmd in [
            ("📄 Fiche de suivi PDF", "PDF",   "#dc2626", self._export_pdf),
            ("📊 Export Excel",       "Excel", "#16a34a", self._export_excel),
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
            seances = Seance.get_par_enseignant(self.user.id_user)
            exporter_pdf(seances, titre=f"Fiche de Suivi - {self.user.nom_complet}", chemin=chemin)
            messagebox.showinfo("Succès", f"PDF généré :\n{chemin}")

    def _export_excel(self):
        from Utils.export import exporter_excel
        chemin = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                              filetypes=[("Excel", "*.xlsx")])
        if chemin:
            seances = Seance.get_par_enseignant(self.user.id_user)
            exporter_excel(seances, titre=f"Suivi - {self.user.nom_complet}", chemin=chemin)
            messagebox.showinfo("Succès", f"Excel généré :\n{chemin}")

    # ── DÉCONNEXION ───────────────────────────────────────
    def _logout(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter ?"):
            self.destroy()
            self.on_logout()






