import customtkinter as ctk
from Models.utilisateurs import Utilisateur


class LoginView(ctk.CTk):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success

        self.title("Cahier de Texte Numérique - ESITEC")
        self.geometry("460x620")
        self.resizable(True, False)
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self._build_ui()
        self._center_window()

    def _center_window(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 460) // 2
        y = (self.winfo_screenheight() - 620) // 2
        self.geometry(f"460x620+{x}+{y}")

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#7db0da", corner_radius=30, height=150)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="📚",
                     font=ctk.CTkFont(family="Bahnschrift", size=48)).pack(pady=(20, 5))
        ctk.CTkLabel(header, text="SchoolText",
                     font=ctk.CTkFont(family="Bahnschrift", size=35, weight="bold"),
                     text_color="black").pack()
        ctk.CTkLabel(header, text="Cahier de Texte Numérique",
                     font=ctk.CTkFont(family="Bahnschrift", size=10, weight="bold"),
                     text_color="#23272A").pack()

        # Formulaire
        form = ctk.CTkFrame(self, fg_color="#f0f8ff")
        form.pack(fill="both", expand=True, padx=40, pady=25)

        ctk.CTkLabel(form, text="Connexion",
                     font=ctk.CTkFont(family="Bahnschrift", size=20, weight="bold")).pack(anchor="w", pady=(0, 15))

        # Profil
        ctk.CTkLabel(form, text="Profil",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        self.profil_var = ctk.StringVar(value="CHEF_DEPARTEMENT")
        self.profil_menu = ctk.CTkSegmentedButton(
            form,
            values=["Chef de département", "Enseignant", "Responsable de classe"],
            command=self._on_profil_change
        )
        self.profil_menu.set("CHEF DÉPT.")
        self.profil_menu.pack(fill="x", pady=(4, 14))

        # Email
        ctk.CTkLabel(form, text="Adresse Email",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        self.email_entry = ctk.CTkEntry(form, placeholder_text="votre@email.sn",
                                        height=42, font=ctk.CTkFont(family="Bahnschrift", size=13))
        self.email_entry.pack(fill="x", pady=(4, 14))

        # Mot de passe
        ctk.CTkLabel(form, text="Mot de Passe",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(anchor="w")
        self.pwd_entry = ctk.CTkEntry(form, placeholder_text="••••••••",
                                      show="•", height=42,
                                      font=ctk.CTkFont(family="Bahnschrift", size=13))
        self.pwd_entry.pack(fill="x", pady=(4, 6))
        self.pwd_entry.bind("<Return>", lambda e: self._login())

        # Afficher mot de passe
        self.show_pwd = ctk.CTkCheckBox(form, text="Afficher le mot de passe",
                                         font=ctk.CTkFont(family="Bahnschrift", size=12),
                                         command=self._toggle_pwd)
        self.show_pwd.pack(anchor="w", pady=(0, 15))

        # Message erreur
        self.msg_label = ctk.CTkLabel(form, text="",
                                       text_color="#d32f2f",
                                       font=ctk.CTkFont(family="Bahnschrift", size=12))
        self.msg_label.pack()

        # Bouton connexion
        self.login_btn = ctk.CTkButton(form, text="Se Connecter",
                                        height=44,
                                        font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
                                        fg_color="#81b3d0",
                                        hover_color="#5f9bc1",
                                        command=self._login)
        self.login_btn.pack(fill="x", pady=(8, 0))

        # Info compte admin
        info = ctk.CTkFrame(form, fg_color="#e3f2fd", corner_radius=8)
        info.pack(fill="x", pady=(15, 0))
        ctk.CTkLabel(info, text="Compte admin par défaut :",
                     font=ctk.CTkFont(family="Bahnschrift", size=11, weight="bold"),
                     text_color="#1565c0").pack(anchor="w", padx=12, pady=(8, 2))
        ctk.CTkLabel(info, text="EMAIL : ADMIN@ESITEC.SN  |  MDP : ADMIN123",
                     font=ctk.CTkFont(family="Bahnschrift", size=11),
                     text_color="#0d47a1").pack(anchor="w", padx=12, pady=(0, 8))

    def _on_profil_change(self, value):
        """Met à jour le profil sélectionné."""
        profil_map = {
            "Chef de département":   "CHEF_DEPARTEMENT",
            "Enseignant":   "ENSEIGNANT",
            "Responsable de classe": "RESPONSABLE_CLASSE"
        }
        self.profil_var.set(profil_map.get(value, "CHEF_DEPARTEMENT"))

    def _toggle_pwd(self):
        if self.show_pwd.get():
            self.pwd_entry.configure(show="")
        else:
            self.pwd_entry.configure(show="•")

    def _login(self):
        email  = self.email_entry.get().strip()
        pwd    = self.pwd_entry.get().strip()
        profil = self.profil_var.get()

        if not email or not pwd:
            self.msg_label.configure(text="⚠ VEUILLEZ REMPLIR TOUS LES CHAMPS.")
            return

        self.login_btn.configure(state="disabled", text="CONNEXION...")
        self.update()

        user = Utilisateur.authentifier(email, pwd)

        if user:
            # Vérifier que le profil correspond au rôle
            if user.role != profil:
                self.msg_label.configure(text="❌ PROFIL INCORRECT POUR CE COMPTE.")
                self.login_btn.configure(state="normal", text="SE CONNECTER")
                return
            self.destroy()
            self.on_login_success(user)
        else:
            self.msg_label.configure(text="❌ EMAIL OU MOT DE PASSE INCORRECT.")
            self.login_btn.configure(state="normal", text="Se connnecter")






