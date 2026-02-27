"""
Vue Dashboard - Statistiques et aperçu général
"""
import tkinter as tk
from config.settings import COLORS, FONTS
from models import get_dashboard_stats


class DashboardView(tk.Frame):
    """Panneau Dashboard avec statistiques visuelles."""

    def __init__(self, parent, user: dict):
        super().__init__(parent, bg=COLORS['light'])
        self.user = user
        self._build_ui()

    def _build_ui(self):
        # Title bar
        title_bar = tk.Frame(self, bg=COLORS['light'], pady=10)
        title_bar.pack(fill='x', padx=20)
        tk.Label(title_bar, text="📊  Tableau de Bord", font=FONTS['title'],
                 bg=COLORS['light'], fg=COLORS['primary']).pack(side='left')
        btn_refresh = tk.Button(title_bar, text="↻ Actualiser", font=FONTS['small'],
                                bg=COLORS['secondary'], fg=COLORS['white'], relief='flat',
                                cursor='hand2', padx=10, pady=4, command=self.refresh)
        btn_refresh.pack(side='right')

        self.content = tk.Frame(self, bg=COLORS['light'])
        self.content.pack(fill='both', expand=True, padx=20, pady=10)
        self.refresh()

    def refresh(self):
        for w in self.content.winfo_children():
            w.destroy()
        try:
            stats = get_dashboard_stats()
            self._draw_stats(stats)
        except Exception as e:
            tk.Label(self.content, text=f"Erreur: {e}", bg=COLORS['light'],
                     fg=COLORS['danger'], font=FONTS['body']).pack(pady=20)

    def _draw_stats(self, s):
        # --- Row 1: KPI Cards ---
        row1 = tk.Frame(self.content, bg=COLORS['light'])
        row1.pack(fill='x', pady=(0, 15))

        kpis = [
            ("🎓", "Étudiants Inscrits", str(s['total_etudiants']), COLORS['secondary']),
            ("💰", "Total Droits (Ariary)", f"{s['total_droits']:,.0f}", COLORS['accent']),
            ("👤", "Utilisateurs", str(s['total_users']), COLORS['primary']),
            ("📋", "Total Opérations", str(s['total_actions']), COLORS['warning']),
        ]
        for icon, label, value, color in kpis:
            self._kpi_card(row1, icon, label, value, color)

        # --- Row 2: Audit breakdown ---
        row2 = tk.Frame(self.content, bg=COLORS['light'])
        row2.pack(fill='x', pady=(0, 15))

        tk.Label(row2, text="Résumé des Opérations d'Audit",
                 font=FONTS['subtitle'], bg=COLORS['light'], fg=COLORS['primary']).pack(anchor='w', pady=(0, 8))

        audit_row = tk.Frame(row2, bg=COLORS['light'])
        audit_row.pack(fill='x')

        audit_cards = [
            ("➕", "Insertions", str(s['nb_insertions']), '#27AE60', COLORS['insert_color']),
            ("✏️", "Modifications", str(s['nb_modifications']), COLORS['warning'], COLORS['update_color']),
            ("🗑️", "Suppressions", str(s['nb_suppressions']), COLORS['danger'], COLORS['delete_color']),
        ]
        for icon, label, value, color, bg in audit_cards:
            self._audit_card(audit_row, icon, label, value, color, bg)

        # --- Row 3: Top users + Recent activity ---
        row3 = tk.Frame(self.content, bg=COLORS['light'])
        row3.pack(fill='both', expand=True)

        # Top users table
        left = tk.Frame(row3, bg=COLORS['white'], relief='flat', bd=1)
        left.pack(side='left', fill='both', expand=True, padx=(0, 8))
        tk.Label(left, text="👥 Top Utilisateurs (par activité)", font=FONTS['heading'],
                 bg=COLORS['white'], fg=COLORS['primary'], pady=10).pack(fill='x', padx=10)

        headers = ["Utilisateur", "Nb Actions"]
        cols = tk.Frame(left, bg=COLORS['header_table'])
        cols.pack(fill='x', padx=10)
        for h in headers:
            tk.Label(cols, text=h, font=FONTS['table_header'], bg=COLORS['header_table'],
                     fg=COLORS['white'], padx=10, pady=5, width=20).pack(side='left')

        for i, u in enumerate(s['top_users']):
            bg = COLORS['row_even'] if i % 2 == 0 else COLORS['row_odd']
            row = tk.Frame(left, bg=bg)
            row.pack(fill='x', padx=10)
            tk.Label(row, text=u['utilisateur'] or 'system', font=FONTS['table_body'],
                     bg=bg, padx=10, pady=5, width=20, anchor='w').pack(side='left')
            tk.Label(row, text=str(u['nb_actions']), font=FONTS['table_body'],
                     bg=bg, padx=10, pady=5, width=20, anchor='w').pack(side='left')

        if not s['top_users']:
            tk.Label(left, text="Aucune donnée", font=FONTS['body'],
                     bg=COLORS['white'], fg=COLORS['text_light']).pack(pady=20)

        # Activité récente
        right = tk.Frame(row3, bg=COLORS['white'], relief='flat', bd=1)
        right.pack(side='left', fill='both', expand=True)
        tk.Label(right, text="📅 Activité Récente (7 jours)", font=FONTS['heading'],
                 bg=COLORS['white'], fg=COLORS['primary'], pady=10).pack(fill='x', padx=10)

        activity_headers = ["Jour", "Action", "Nb"]
        cols2 = tk.Frame(right, bg=COLORS['header_table'])
        cols2.pack(fill='x', padx=10)
        col_widths = [15, 12, 8]
        for h, w in zip(activity_headers, col_widths):
            tk.Label(cols2, text=h, font=FONTS['table_header'], bg=COLORS['header_table'],
                     fg=COLORS['white'], padx=8, pady=5, width=w).pack(side='left')

        for i, a in enumerate(s['activity'][:10]):
            bg = COLORS['row_even'] if i % 2 == 0 else COLORS['row_odd']
            row = tk.Frame(right, bg=bg)
            row.pack(fill='x', padx=10)
            vals = [str(a.get('jour', '')), a.get('type_action', ''), str(a.get('nb', ''))]
            for v, w in zip(vals, col_widths):
                tk.Label(row, text=v, font=FONTS['table_body'],
                         bg=bg, padx=8, pady=4, width=w, anchor='w').pack(side='left')

        if not s['activity']:
            tk.Label(right, text="Aucune activité récente", font=FONTS['body'],
                     bg=COLORS['white'], fg=COLORS['text_light']).pack(pady=20)

    def _kpi_card(self, parent, icon, label, value, color):
        card = tk.Frame(parent, bg=COLORS['white'], relief='flat', bd=0, padx=20, pady=15)
        card.pack(side='left', expand=True, fill='both', padx=(0, 10))

        accent_bar = tk.Frame(card, bg=color, width=4)
        accent_bar.pack(side='left', fill='y', padx=(0, 12))

        inner = tk.Frame(card, bg=COLORS['white'])
        inner.pack(side='left', fill='both', expand=True)

        tk.Label(inner, text=icon, font=('Helvetica', 22), bg=COLORS['white']).pack(anchor='w')
        tk.Label(inner, text=value, font=('Helvetica', 26, 'bold'),
                 bg=COLORS['white'], fg=color).pack(anchor='w')
        tk.Label(inner, text=label, font=FONTS['small'],
                 bg=COLORS['white'], fg=COLORS['text_light']).pack(anchor='w')

    def _audit_card(self, parent, icon, label, value, color, bg_color):
        card = tk.Frame(parent, bg=bg_color, padx=20, pady=15, relief='flat', bd=1)
        card.pack(side='left', expand=True, fill='both', padx=(0, 10))
        tk.Label(card, text=f"{icon}  {label}", font=FONTS['heading'],
                 bg=bg_color, fg=color).pack(anchor='w')
        tk.Label(card, text=value, font=('Helvetica', 32, 'bold'),
                 bg=bg_color, fg=color).pack(anchor='w')
