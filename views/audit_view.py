"""
Vue Audit - type_action | date_maj | matricule | nom |
            droit_ancien | droit_nouv | utilisateur
+ résumé nb insertions / modifications / suppressions en bas
"""
import tkinter as tk
from tkinter import ttk, messagebox
from config.settings import COLORS, FONTS
from models import get_all_audit, get_audit_stats, clear_audit

COLS = (
    'Type Action',
    'Date Mise à Jour',
    'Matricule',
    'Nom',
    'Droit Ancien (Ar)',
    'Droit Nouveau (Ar)',
    'Utilisateur',
)

COL_WIDTH = {
    'Type Action':        110,
    'Date Mise à Jour':   160,
    'Matricule':          110,
    'Nom':                180,
    'Droit Ancien (Ar)':  140,
    'Droit Nouveau (Ar)': 140,
    'Utilisateur':        120,
}


class AuditView(tk.Frame):

    def __init__(self, parent, user: dict):
        super().__init__(parent, bg=COLORS['light'])
        self.user         = user
        self.stats_labels = {}
        self.filter_var   = tk.StringVar(value='TOUS')
        self._sort_col    = None
        self._sort_asc    = True
        self._build_ui()

    def _build_ui(self):
        self._build_header()
        self._build_filter_bar()
        self._build_table()
        self._build_stats_footer()
        # Chargement EN DERNIER après construction complète
        self.after(100, self.refresh)

    # ── Header ───────────────────────────────────────────────
    def _build_header(self):
        header = tk.Frame(self, bg=COLORS['light'], pady=10)
        header.pack(fill='x', padx=20)

        tk.Label(header, text="🔍  Journal d'Audit",
                 font=FONTS['title'],
                 bg=COLORS['light'],
                 fg=COLORS['primary']).pack(side='left')

        btn_frame = tk.Frame(header, bg=COLORS['light'])
        btn_frame.pack(side='right')

        tk.Button(btn_frame, text="↻ Actualiser",
                  font=FONTS['small'],
                  bg=COLORS['secondary'], fg=COLORS['white'],
                  relief='flat', cursor='hand2',
                  padx=10, pady=4,
                  command=self.refresh).pack(side='left', padx=4)

        if self.user.get('role') == 'admin':
            tk.Button(btn_frame, text="🗑️ Vider l'audit",
                      font=FONTS['small'],
                      bg=COLORS['danger'], fg=COLORS['white'],
                      relief='flat', cursor='hand2',
                      padx=10, pady=4,
                      command=self._clear_audit).pack(side='left', padx=4)

    # ── Filtre ───────────────────────────────────────────────
    def _build_filter_bar(self):
        bar = tk.Frame(self, bg=COLORS['light'])
        bar.pack(fill='x', padx=20, pady=(0, 6))

        tk.Label(bar, text="Filtrer par type d'action :",
                 font=FONTS['body'],
                 bg=COLORS['light'],
                 fg=COLORS['text']).pack(side='left')

        for val, color in [
            ('TOUS',   COLORS['primary']),
            ('INSERT', '#27AE60'),
            ('UPDATE', COLORS['warning']),
            ('DELETE', COLORS['danger']),
        ]:
            tk.Radiobutton(
                bar, text=val,
                variable=self.filter_var, value=val,
                font=FONTS['small'],
                bg=COLORS['light'], fg=color,
                activebackground=COLORS['light'],
                selectcolor=COLORS['white'],
                command=self.refresh
            ).pack(side='left', padx=8)

    # ── Tableau ──────────────────────────────────────────────
    def _build_table(self):
        outer = tk.Frame(self, bg=COLORS['white'])
        outer.pack(fill='both', expand=True, padx=20, pady=(0, 5))

        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Audit.Treeview',
                        font=FONTS['table_body'],
                        rowheight=30,
                        fieldbackground=COLORS['white'])
        style.configure('Audit.Treeview.Heading',
                        font=FONTS['table_header'],
                        background=COLORS['header_table'],
                        foreground=COLORS['white'])
        style.map('Audit.Treeview',
                  background=[('selected', COLORS['secondary'])],
                  foreground=[('selected', COLORS['white'])])

        inner = tk.Frame(outer, bg=COLORS['white'])
        inner.pack(fill='both', expand=True, padx=8, pady=8)
        inner.grid_rowconfigure(0, weight=1)
        inner.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            inner,
            columns=COLS,
            show='headings',
            style='Audit.Treeview',
            selectmode='browse',
        )

        for col in COLS:
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort_by(c))
            self.tree.column(col,
                             width=COL_WIDTH[col],
                             anchor='center',
                             minwidth=60,
                             stretch=True)

        vsb = ttk.Scrollbar(inner, orient='vertical',
                            command=self.tree.yview)
        hsb = ttk.Scrollbar(inner, orient='horizontal',
                            command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set,
                            xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')

        self.tree.tag_configure('INSERT',
                                background=COLORS['insert_color'],
                                foreground='#1D6A36')
        self.tree.tag_configure('UPDATE',
                                background=COLORS['update_color'],
                                foreground='#7D6608')
        self.tree.tag_configure('DELETE',
                                background=COLORS['delete_color'],
                                foreground='#922B21')

        self.lbl_count = tk.Label(outer, text='',
                                   font=FONTS['small'],
                                   bg=COLORS['white'],
                                   fg=COLORS['text_light'])
        self.lbl_count.pack(anchor='e', padx=10, pady=(0, 4))

    # ── Stats footer ─────────────────────────────────────────
    def _build_stats_footer(self):
        frame = tk.Frame(self, bg=COLORS['white'], relief='flat', bd=1)
        frame.pack(fill='x', padx=20, pady=(0, 12))

        tk.Label(frame, text="📊  Résumé des opérations :",
                 font=FONTS['heading'],
                 bg=COLORS['white'], fg=COLORS['primary'],
                 padx=15, pady=10).pack(side='left')

        right = tk.Frame(frame, bg=COLORS['white'])
        right.pack(side='right', padx=15, pady=8)

        for key, label, color, bg_color in [
            ('nb_insertions',   '➕  Insertions',    '#27AE60',        COLORS['insert_color']),
            ('nb_modifications','✏️  Modifications', COLORS['warning'], COLORS['update_color']),
            ('nb_suppressions', '🗑️  Suppressions',  COLORS['danger'],  COLORS['delete_color']),
            ('total',           '📋  Total',          COLORS['primary'], COLORS['light']),
        ]:
            badge = tk.Frame(right, bg=bg_color,
                             padx=18, pady=8,
                             relief='flat', bd=1)
            badge.pack(side='left', padx=6)
            tk.Label(badge, text=label, font=FONTS['small'],
                     bg=bg_color, fg=color).pack()
            lbl = tk.Label(badge, text='0',
                           font=('Helvetica', 22, 'bold'),
                           bg=bg_color, fg=color)
            lbl.pack()
            self.stats_labels[key] = lbl

    # ─────────────────────────────────────────────────────────
    def refresh(self):
        if not hasattr(self, 'tree'):
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            rows = get_all_audit()
            print(f"[AUDIT VIEW] rows reçus : {len(rows)}")

            # Filtre
            fv = self.filter_var.get()
            if fv != 'TOUS':
                rows = [r for r in rows if r['type_action'] == fv]

            for r in rows:
                action = r['type_action']
                icon   = {'INSERT': '➕', 'UPDATE': '✏️',
                          'DELETE': '🗑️'}.get(action, '')

                # droit_ancien
                if action == 'INSERT' or r['droit_ancien'] is None:
                    da = '—'
                else:
                    try:
                        da = f"{float(r['droit_ancien']):,.0f}"
                    except Exception:
                        da = str(r['droit_ancien'])

                # droit_nouv
                if action == 'DELETE' or r['droit_nouv'] is None:
                    dn = '—'
                else:
                    try:
                        dn = f"{float(r['droit_nouv']):,.0f}"
                    except Exception:
                        dn = str(r['droit_nouv'])

                self.tree.insert('', 'end',
                    values=(
                        f"{icon} {action}",
                        r['date_maj'],
                        r['matricule'],
                        r['nom'],
                        da,
                        dn,
                        r['utilisateur'],
                    ),
                    tags=(action,)
                )

            self.lbl_count.config(
                text=f"Total affiché : {len(rows)} enregistrement(s)")
            self._update_stats()

        except Exception as e:
            print(f"[AUDIT VIEW ERROR] {e}")
            messagebox.showerror("Erreur",
                                 f"Impossible de charger l'audit :\n{e}")

    def _update_stats(self):
        if not self.stats_labels:
            return
        try:
            s = get_audit_stats()
            self.stats_labels['nb_insertions'].config(
                text=str(s.get('nb_insertions')   or 0))
            self.stats_labels['nb_modifications'].config(
                text=str(s.get('nb_modifications') or 0))
            self.stats_labels['nb_suppressions'].config(
                text=str(s.get('nb_suppressions')  or 0))
            self.stats_labels['total'].config(
                text=str(s.get('total')            or 0))
        except Exception as e:
            print(f"[STATS ERROR] {e}")

    def _sort_by(self, col):
        if self._sort_col == col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col = col
            self._sort_asc = True
        rows = [(self.tree.set(item, col), item)
                for item in self.tree.get_children('')]
        rows.sort(reverse=not self._sort_asc)
        for i, (_, item) in enumerate(rows):
            self.tree.move(item, '', i)

    def _clear_audit(self):
        if messagebox.askyesno("Confirmation",
                               "Vider l'audit ?\n⚠️ Irréversible !"):
            if clear_audit():
                self.refresh()
                messagebox.showinfo("Succès", "✅ Journal d'audit vidé.")
            else:
                messagebox.showerror("Erreur",
                                     "Impossible de vider l'audit.")