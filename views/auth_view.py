"""
Vue Login / Registre - Fenêtre d'authentification
"""
import tkinter as tk
from config.settings import COLORS, FONTS, APP_TITLE
from models import login_user, register_user


class AuthWindow(tk.Tk):
    """Fenêtre principale d'authentification."""

    def __init__(self):
        super().__init__()
        self.title(f"{APP_TITLE} - Connexion")
        self.geometry("450x660")
        self.resizable(False, False)
        self.configure(bg=COLORS['primary'])
        self.logged_user = None
        self.entries = {}

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.quit)

    def _build_ui(self):
        # ── Header ──────────────────────────────────────
        header = tk.Frame(self, bg=COLORS['primary'], pady=15)
        header.pack(fill='x')

        tk.Label(header, text="🎓", font=('Helvetica', 32),
                 bg=COLORS['primary'], fg=COLORS['white']).pack()

        tk.Label(header, text="Gestion des Inscriptions",
                 font=FONTS['logo'],
                 bg=COLORS['primary'], fg=COLORS['white']).pack()

        tk.Label(header, text="Système d'Audit Étudiant",
                 font=FONTS['small'],
                 bg=COLORS['primary'], fg='#95a5a6').pack()

        # ── Card blanche ─────────────────────────────────
        self.card = tk.Frame(self, bg=COLORS['white'], padx=30, pady=15)
        self.card.pack(fill='both', expand=True, padx=20, pady=(0, 15))

        # ── Onglets Connexion / Inscription ──────────────
        self.tab_frame = tk.Frame(self.card, bg=COLORS['white'])
        self.tab_frame.pack(fill='x', pady=(0, 10))

        self.active_tab = tk.StringVar(value='login')

        self.btn_login_tab = tk.Button(
            self.tab_frame, text="Connexion",
            font=FONTS['heading'],
            command=lambda: self._switch_tab('login'),
            relief='flat', bd=0, cursor='hand2',
            bg=COLORS['secondary'], fg=COLORS['white'],
            padx=15, pady=8
        )
        self.btn_login_tab.pack(side='left', expand=True, fill='x')

        self.btn_reg_tab = tk.Button(
            self.tab_frame, text="Inscription",
            font=FONTS['heading'],
            command=lambda: self._switch_tab('register'),
            relief='flat', bd=0, cursor='hand2',
            bg=COLORS['light'], fg=COLORS['text'],
            padx=15, pady=8
        )
        self.btn_reg_tab.pack(side='left', expand=True, fill='x')

        # ── Conteneur des formulaires ────────────────────
        self.form_container = tk.Frame(self.card, bg=COLORS['white'])
        self.form_container.pack(fill='both', expand=True)

        self._build_login_form()
        self._build_register_form()
        self._switch_tab('login')

    # ────────────────────────────────────────────────────
    #  FORMULAIRE CONNEXION
    # ────────────────────────────────────────────────────
    def _build_login_form(self):
        self.login_frame = tk.Frame(self.form_container, bg=COLORS['white'])

        self._field(self.login_frame, "Nom d'utilisateur", 'login_user')
        self._field(self.login_frame, "Mot de passe", 'login_pass', show='*')

        self.lbl_login_msg = tk.Label(
            self.login_frame, text='',
            font=FONTS['small'],
            bg=COLORS['white'], fg=COLORS['danger']
        )
        self.lbl_login_msg.pack(pady=(4, 0))

        tk.Button(
            self.login_frame,
            text="🔐 Se Connecter",
            font=FONTS['button'],
            bg=COLORS['secondary'], fg=COLORS['white'],
            relief='flat', cursor='hand2',
            padx=20, pady=9,
            command=self._do_login
        ).pack(fill='x', pady=8)

        # Appuyer sur Entrée = connexion
        self.entries['login_pass'].bind('<Return>', lambda e: self._do_login())
        self.entries['login_user'].bind('<Return>', lambda e: self._do_login())

    # ────────────────────────────────────────────────────
    #  FORMULAIRE REGISTRE
    # ────────────────────────────────────────────────────
    def _build_register_form(self):
        self.register_frame = tk.Frame(self.form_container, bg=COLORS['white'])

        self._field(self.register_frame, "Nom d'utilisateur", 'reg_user')
        self._field(self.register_frame, "Mot de passe", 'reg_pass', show='*')
        self._field(self.register_frame, "Confirmer le mot de passe", 'reg_pass2', show='*')

        self.lbl_reg_msg = tk.Label(
            self.register_frame, text='',
            font=FONTS['small'],
            bg=COLORS['white'], fg=COLORS['danger']
        )
        self.lbl_reg_msg.pack(pady=(4, 0))

        # ✅ Bouton Valider / Créer un compte
        tk.Button(
            self.register_frame,
            text="✅ Valider l'inscription",
            font=FONTS['button'],
            bg=COLORS['accent'], fg=COLORS['white'],
            relief='flat', cursor='hand2',
            padx=20, pady=9,
            command=self._do_register
        ).pack(fill='x', pady=(6, 3))

        # Bouton retour connexion
        tk.Button(
            self.register_frame,
            text="← Retour à la connexion",
            font=FONTS['small'],
            bg=COLORS['light'], fg=COLORS['text'],
            relief='flat', cursor='hand2',
            pady=6,
            command=lambda: self._switch_tab('login')
        ).pack(fill='x')

        # Appuyer sur Entrée = valider
        self.entries['reg_pass2'].bind('<Return>', lambda e: self._do_register())

    # ────────────────────────────────────────────────────
    #  UTILITAIRES
    # ────────────────────────────────────────────────────
    def _field(self, parent, label_text, key, show=None):
        """Crée un champ label + entry et l'enregistre dans self.entries."""
        tk.Label(
            parent, text=label_text,
            font=FONTS['body'],
            bg=COLORS['white'], fg=COLORS['text'],
            anchor='w'
        ).pack(fill='x', pady=(5, 1))

        entry = tk.Entry(
            parent,
            font=FONTS['body'],
            show=show or '',
            relief='solid', bd=1,
            bg='#fafafa'
        )
        entry.pack(fill='x', ipady=5)
        self.entries[key] = entry

    def _switch_tab(self, tab):
        """Bascule entre l'onglet Connexion et Inscription."""
        self.active_tab.set(tab)
        if tab == 'login':
            self.register_frame.pack_forget()
            self.login_frame.pack(fill='both', expand=True)
            self.btn_login_tab.config(bg=COLORS['secondary'], fg=COLORS['white'])
            self.btn_reg_tab.config(bg=COLORS['light'], fg=COLORS['text'])
            # Remettre focus sur le champ utilisateur
            self.entries['login_user'].focus_set()
        else:
            self.login_frame.pack_forget()
            self.register_frame.pack(fill='both', expand=True)
            self.btn_reg_tab.config(bg=COLORS['secondary'], fg=COLORS['white'])
            self.btn_login_tab.config(bg=COLORS['light'], fg=COLORS['text'])
            self.entries['reg_user'].focus_set()

    # ────────────────────────────────────────────────────
    #  ACTIONS
    # ────────────────────────────────────────────────────
    def _do_login(self):
        """Vérifie les identifiants et ouvre l'application."""
        username = self.entries['login_user'].get().strip()
        password = self.entries['login_pass'].get().strip()

        if not username or not password:
            self.lbl_login_msg.config(
                text="⚠️ Veuillez remplir tous les champs.",
                fg=COLORS['warning']
            )
            return

        user = login_user(username, password)
        if user:
            self.logged_user = user
            self.destroy()
        else:
            self.lbl_login_msg.config(
                text="❌ Identifiants incorrects.",
                fg=COLORS['danger']
            )
            self.entries['login_pass'].delete(0, 'end')
            self.entries['login_pass'].focus_set()

    def _do_register(self):
        """Crée un nouveau compte utilisateur."""
        username = self.entries['reg_user'].get().strip()
        password = self.entries['reg_pass'].get().strip()
        password2 = self.entries['reg_pass2'].get().strip()

        # ── Validations ──
        if not username or not password or not password2:
            self.lbl_reg_msg.config(
                text="⚠️ Tous les champs sont obligatoires.",
                fg=COLORS['warning']
            )
            return

        if len(username) < 3:
            self.lbl_reg_msg.config(
                text="⚠️ Nom d'utilisateur trop court (min. 3 caractères).",
                fg=COLORS['warning']
            )
            return

        if password != password2:
            self.lbl_reg_msg.config(
                text="❌ Les mots de passe ne correspondent pas.",
                fg=COLORS['danger']
            )
            self.entries['reg_pass'].delete(0, 'end')
            self.entries['reg_pass2'].delete(0, 'end')
            self.entries['reg_pass'].focus_set()
            return

        if len(password) < 4:
            self.lbl_reg_msg.config(
                text="⚠️ Mot de passe trop court (min. 4 caractères).",
                fg=COLORS['warning']
            )
            return

        # ── Enregistrement ──
        ok, msg = register_user(username, password)
        if ok:
            self.lbl_reg_msg.config(
                text=f"✅ {msg} Vous pouvez vous connecter.",
                fg=COLORS['accent']
            )
            # Vider les champs
            self.entries['reg_user'].delete(0, 'end')
            self.entries['reg_pass'].delete(0, 'end')
            self.entries['reg_pass2'].delete(0, 'end')
            # Basculer vers connexion après 1.5 secondes
            self.after(1500, lambda: self._switch_tab('login'))
        else:
            self.lbl_reg_msg.config(
                text=f"❌ {msg}",
                fg=COLORS['danger']
            )