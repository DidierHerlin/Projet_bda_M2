"""
Point d'entrée principal de l'application
Système de Gestion et d'Audit des Inscriptions Étudiantes
"""
import sys
import os

# Ajouter le répertoire courant au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.schema import setup_database
from views.auth_view import AuthWindow
from controllers.main_app import MainApp


def main():
    print("=" * 55)
    print("  Système de Gestion des Inscriptions Étudiantes")
    print("  Version 1.0 | Python + MySQL + Tkinter")
    print("=" * 55)

    # 1) Initialiser la base de données (tables + triggers)
    try:
        print("[INIT] Initialisation de la base de données...")
        setup_database()
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Erreur de connexion",
            f"Impossible de se connecter à MySQL.\n\n"
            f"Vérifiez les paramètres dans config/database.py\n\n"
            f"Erreur: {e}"
        )
        root.destroy()
        sys.exit(1)

    # 2) Afficher la fenêtre d'authentification
    auth = AuthWindow()
    auth.mainloop()

    # 3) Si login réussi, ouvrir l'application principale
    if auth.logged_user:
        app = MainApp(auth.logged_user)
        app.mainloop()
    else:
        print("[INFO] Aucune connexion. Application fermée.")

    print("[INFO] Application terminée.")


if __name__ == '__main__':
    main()
