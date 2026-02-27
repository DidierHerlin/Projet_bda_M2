"""
Fenêtre principale de l'application avec navigation sidebar
"""
import tkinter as tk
from tkinter import messagebox
from config.settings import COLORS, FONTS, WINDOW_SIZE, APP_TITLE
from views.dashboard_view import DashboardView
from views.inscription_view import InscriptionView
from views.audit_view import AuditView


class MainApp(tk.Tk):
    """Fenêtre principale post-connexion avec sidebar."""

    def __init__(self, user: dict):
        super().__init__()
        self.user = user
        self.title(f"{APP_TITLE} — {user['username'].capitalize()}")
        self.geometry(WINDOW_SIZE)
        self.minsize(900, 600)
        self.configure(bg=COLORS['light'])

        self._active_page = None
        self._sidebar_buttons = {}
        self._build_ui()
        self._navigate('dashboard')

    def _build_ui(self):
        # Sidebar
        self.sidebar = tk.Frame(self, bg=COLORS['primary'], width=220)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Logo / App name
        logo_frame = tk.Frame(self.sidebar, bg=COLORS['primary'], pady=25)
        logo_frame.pack(fill='x')
        tk.Label(logo_frame, text="🎓", font=('Helvetica', 32),
                 bg=COLORS['primary'], fg=COLORS['white']).pack()
        tk.Label(logo_frame, text="Inscriptions", font=FONTS['logo'],
                 bg=COLORS['primary'], fg=COLORS['white']).pack()
        tk.Label(logo_frame, text="Système d'Audit", font=FONTS['small'],
                 bg=COLORS['primary'], fg='#95a5a6').pack()

        # Separator
        tk.Frame(self.sidebar, bg='#34495e', height=1).pack(fill='x', padx=15, pady=5)

        # Navigation items
        nav_items = [
            ('dashboard', '📊', 'Dashboard'),
            ('inscriptions', '📝', 'Inscriptions'),
            ('audit', '🔍', "Journal d'Audit"),
        ]
        for page_id, icon, label in nav_items:
            self._nav_button(page_id, icon, label)

        # Spacer
        tk.Frame(self.sidebar, bg=COLORS['primary']).pack(expand=True, fill='both')

        # Separator
        tk.Frame(self.sidebar, bg='#34495e', height=1).pack(fill='x', padx=15, pady=5)

        # User info at bottom
        user_frame = tk.Frame(self.sidebar, bg='#34495e', padx=15, pady=12)
        user_frame.pack(fill='x', side='bottom')
        tk.Label(user_frame, text=f"👤 {self.user['username']}", font=FONTS['body'],
                 bg='#34495e', fg=COLORS['white'], anchor='w').pack(fill='x')
        role_color = '#F39C12' if self.user['role'] == 'admin' else '#95a5a6'
        tk.Label(user_frame, text=f"Rôle: {self.user['role'].upper()}", font=FONTS['small'],
                 bg='#34495e', fg=role_color, anchor='w').pack(fill='x')

        tk.Button(user_frame, text="🚪 Déconnexion", font=FONTS['small'],
                  bg=COLORS['danger'], fg=COLORS['white'], relief='flat',
                  cursor='hand2', pady=6, command=self._logout).pack(fill='x', pady=(10, 0))

        # Content area
        self.content_area = tk.Frame(self, bg=COLORS['light'])
        self.content_area.pack(side='left', fill='both', expand=True)

    def _nav_button(self, page_id, icon, label):
        btn = tk.Button(
            self.sidebar, text=f"  {icon}  {label}",
            font=FONTS['sidebar'], anchor='w',
            bg=COLORS['primary'], fg='#BDC3C7',
            activebackground=COLORS['sidebar_hover'],
            activeforeground=COLORS['white'],
            relief='flat', bd=0, cursor='hand2',
            padx=15, pady=12,
            command=lambda: self._navigate(page_id)
        )
        btn.pack(fill='x')
        btn.bind('<Enter>', lambda e, b=btn: b.config(
            bg=COLORS['sidebar_hover'] if self._active_page != page_id else COLORS['secondary'],
            fg=COLORS['white']))
        btn.bind('<Leave>', lambda e, b=btn, p=page_id: b.config(
            bg=COLORS['secondary'] if self._active_page == p else COLORS['primary'],
            fg=COLORS['white'] if self._active_page == p else '#BDC3C7'))
        self._sidebar_buttons[page_id] = btn

    def _navigate(self, page_id):
        if self._active_page == page_id:
            return

        # Reset previous button
        if self._active_page and self._active_page in self._sidebar_buttons:
            self._sidebar_buttons[self._active_page].config(
                bg=COLORS['primary'], fg='#BDC3C7')

        # Activate new button
        self._active_page = page_id
        if page_id in self._sidebar_buttons:
            self._sidebar_buttons[page_id].config(
                bg=COLORS['secondary'], fg=COLORS['white'])

        # Clear content
        for w in self.content_area.winfo_children():
            w.destroy()

        # Load page
        if page_id == 'dashboard':
            page = DashboardView(self.content_area, self.user)
        elif page_id == 'inscriptions':
            page = InscriptionView(self.content_area, self.user)
        elif page_id == 'audit':
            page = AuditView(self.content_area, self.user)
        else:
            return

        page.pack(fill='both', expand=True)

    def _logout(self):
        confirm = messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter ?")
        if confirm:
            self.destroy()
