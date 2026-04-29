import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from Views.login_view import LoginView
import tkinter.font as tkfont
import customtkinter as ctk

def appliquer_police_globale():
    """Applique une police globale à toute l'application.

    Si la police désirée n'est pas installée, on rechute sur une valeur
    sûre pour éviter les erreurs Tkinter (TclError).
    """
    # police préférée fournie par l'utilisateur
    police = "Bahnschrift"
    taille = 15            # ← taille par défaut

    # vérifie si la police est disponible dans la liste des familles
    try:
        familles = tkfont.families()
    except Exception:
        familles = []

    if police not in familles:
        # fallback silencieux
        police = "Arial"

    try:
        tkfont.nametofont("TkDefaultFont").configure(family=police, size=taille)
        tkfont.nametofont("TkTextFont").configure(family=police, size=taille)
        tkfont.nametofont("TkFixedFont").configure(family=police, size=taille)
    except Exception as e:
        # si une erreur survient (police invalide, etc.), on applique juste la
        # taille et on ignore le family pour ne pas planter l'application.
        print(f"[WARN] Impossible d'appliquer la police '{police}': {e}")
        try:
            tkfont.nametofont("TkDefaultFont").configure(size=taille)
            tkfont.nametofont("TkTextFont").configure(size=taille)
            tkfont.nametofont("TkFixedFont").configure(size=taille)
        except Exception:
            pass


def on_login_success(user):
    if user.role == "CHEF_DEPARTEMENT":
        from Views.chef_dept_view import ChefDeptView
        app = ChefDeptView(user, on_logout=lancer_login)
        app.mainloop()
    elif user.role == "ENSEIGNANT":
        from Views.enseignant_view import EnseignantView
        app = EnseignantView(user, on_logout=lancer_login)
        app.mainloop()
    elif user.role == "RESPONSABLE_CLASSE":
        from Views.responsable_view import ResponsableView
        app = ResponsableView(user, on_logout=lancer_login)
        app.mainloop()

def lancer_login():
    login = LoginView(on_login_success=on_login_success)
    appliquer_police_globale()
    login.mainloop()


if __name__ == "__main__":
    lancer_login()