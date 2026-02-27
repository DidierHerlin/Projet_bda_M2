"""
Vue Inscription - Gestion CRUD des étudiants
"""
import tkinter as tk
from tkinter import ttk, messagebox
from config.settings import COLORS, FONTS
from models import (get_all_inscriptions, insert_inscription, update_inscription,
                    delete_inscription, search_inscriptions, set_session_user, get_inscription)


class InscriptionView(tk.Frame):
    """Panneau de gestion des inscriptions étudiantes."""

    def __init__(self, parent, user: dict):
        super().__init__(parent, bg=COLORS['light'])
        self.user = user
        self._selected_matricule = None
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=COLORS['light'], pady=10)
        header.pack(fill='x', padx=20)
        tk.Label(header, text="📝  Gestion des Inscriptions", font=FONTS['title'],
                 bg=COLORS['light'], fg=COLORS['primary']).pack(side='left')

        # Search bar
        search_frame = tk.Frame(self, bg=COLORS['light'])
        search_frame.pack(fill='x', padx=20, pady=(0, 10))
        tk.Label(search_frame, text="🔍 Recherche:", font=FONTS['body'],
                 bg=COLORS['light'], fg=COLORS['text']).pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *a: self._do_search())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                font=FONTS['body'], width=30, relief='solid', bd=1)
        search_entry.pack(side='left', padx=8, ipady=5)

        # Main layout
        main = tk.Frame(self, bg=COLORS['light'])
        main.pack(fill='both', expand=True, padx=20)

        # Left: Form
        form_outer = tk.Frame(main, bg=COLORS['white'], padx=20, pady=20, width=280)
        form_outer.pack(side='left', fill='y', padx=(0, 15))
        form_outer.pack_propagate(False)
        self._build_form(form_outer)

        # Right: Table
        table_outer = tk.Frame(main, bg=COLORS['white'])
        table_outer.pack(side='left', fill='both', expand=True)
        self._build_table(table_outer)

    def _build_form(self, parent):
        tk.Label(parent, text="Formulaire d'Inscription", font=FONTS['subtitle'],
                 bg=COLORS['white'], fg=COLORS['primary']).pack(anchor='w', pady=(0, 15))

        # Matricule
        tk.Label(parent, text="Matricule *", font=FONTS['body'],
                 bg=COLORS['white'], fg=COLORS['text']).pack(anchor='w', pady=(8, 2))
        self.entry_matricule = tk.Entry(parent, font=FONTS['body'], relief='solid', bd=1, bg='#fafafa')
        self.entry_matricule.pack(fill='x', ipady=6)

        # Nom
        tk.Label(parent, text="Nom complet *", font=FONTS['body'],
                 bg=COLORS['white'], fg=COLORS['text']).pack(anchor='w', pady=(8, 2))
        self.entry_nom = tk.Entry(parent, font=FONTS['body'], relief='solid', bd=1, bg='#fafafa')
        self.entry_nom.pack(fill='x', ipady=6)

        # Droit
        tk.Label(parent, text="Droit d'inscription (Ariary) *", font=FONTS['body'],
                 bg=COLORS['white'], fg=COLORS['text']).pack(anchor='w', pady=(8, 2))
        self.entry_droit = tk.Entry(parent, font=FONTS['body'], relief='solid', bd=1, bg='#fafafa')
        self.entry_droit.pack(fill='x', ipady=6)

        self.lbl_form_msg = tk.Label(parent, text='', font=FONTS['small'],
                                     bg=COLORS['white'], fg=COLORS['danger'], wraplength=220)
        self.lbl_form_msg.pack(pady=(8, 0))

        # Buttons
        btn_frame = tk.Frame(parent, bg=COLORS['white'])
        btn_frame.pack(fill='x', pady=15)

        tk.Button(btn_frame, text="➕ Ajouter", font=FONTS['button'],
                  bg=COLORS['accent'], fg=COLORS['white'], relief='flat',
                  cursor='hand2', pady=8, command=self._do_insert).pack(fill='x', pady=2)

        tk.Button(btn_frame, text="✏️ Modifier", font=FONTS['button'],
                  bg=COLORS['warning'], fg=COLORS['white'], relief='flat',
                  cursor='hand2', pady=8, command=self._do_update).pack(fill='x', pady=2)

        tk.Button(btn_frame, text="🗑️ Supprimer", font=FONTS['button'],
                  bg=COLORS['danger'], fg=COLORS['white'], relief='flat',
                  cursor='hand2', pady=8, command=self._do_delete).pack(fill='x', pady=2)

        tk.Button(btn_frame, text="🔄 Réinitialiser", font=FONTS['button'],
                  bg=COLORS['light'], fg=COLORS['text'], relief='flat',
                  cursor='hand2', pady=8, command=self._clear_form).pack(fill='x', pady=2)

    def _build_table(self, parent):
        tk.Label(parent, text="Liste des Inscriptions", font=FONTS['subtitle'],
                 bg=COLORS['white'], fg=COLORS['primary']).pack(anchor='w', padx=15, pady=(15, 8))

        # Treeview
        cols = ('Matricule', 'Nom', "Droit d'Inscription (Ariary)")
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Custom.Treeview', font=FONTS['table_body'], rowheight=32,
                        fieldbackground=COLORS['white'], background=COLORS['white'])
        style.configure('Custom.Treeview.Heading', font=FONTS['table_header'],
                        background=COLORS['header_table'], foreground=COLORS['white'])
        style.map('Custom.Treeview', background=[('selected', COLORS['secondary'])])

        frame_tree = tk.Frame(parent, bg=COLORS['white'])
        frame_tree.pack(fill='both', expand=True, padx=15, pady=(0, 10))

        self.tree = ttk.Treeview(frame_tree, columns=cols, show='headings',
                                 style='Custom.Treeview', selectmode='browse')
        col_widths = {'Matricule': 130, 'Nom': 250, "Droit d'Inscription (Ariary)": 180}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths[col], anchor='center')

        vsb = ttk.Scrollbar(frame_tree, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')

        self.tree.tag_configure('even', background=COLORS['row_even'])
        self.tree.tag_configure('odd', background=COLORS['row_odd'])
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

        # Footer count
        self.lbl_count = tk.Label(parent, text='', font=FONTS['small'],
                                  bg=COLORS['white'], fg=COLORS['text_light'])
        self.lbl_count.pack(anchor='e', padx=15, pady=(0, 10))

        self.refresh_table()

    def refresh_table(self, rows=None):
        for row in self.tree.get_children():
            self.tree.delete(row)
        if rows is None:
            rows = get_all_inscriptions()
        for i, r in enumerate(rows):
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tree.insert('', 'end', values=(
                r['matricule'], r['nom'], f"{float(r['droit_inscription']):,.0f}"
            ), tags=(tag,))
        self.lbl_count.config(text=f"Total: {len(rows)} enregistrement(s)")

    def _do_search(self):
        keyword = self.search_var.get().strip()
        if keyword:
            rows = search_inscriptions(keyword)
        else:
            rows = get_all_inscriptions()
        self.refresh_table(rows)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0])['values']
        if not values:
            return
        matricule = str(values[0])
        self._selected_matricule = matricule
        row = get_inscription(matricule)
        if row:
            self.entry_matricule.delete(0, 'end')
            self.entry_matricule.insert(0, row['matricule'])
            self.entry_nom.delete(0, 'end')
            self.entry_nom.insert(0, row['nom'])
            self.entry_droit.delete(0, 'end')
            self.entry_droit.insert(0, str(row['droit_inscription']))
        self.lbl_form_msg.config(text='')

    def _get_form_values(self):
        mat = self.entry_matricule.get().strip()
        nom = self.entry_nom.get().strip()
        droit_str = self.entry_droit.get().strip()
        if not mat or not nom or not droit_str:
            self.lbl_form_msg.config(text="Tous les champs sont obligatoires.", fg=COLORS['danger'])
            return None
        try:
            droit = float(droit_str)
        except ValueError:
            self.lbl_form_msg.config(text="Droit d'inscription invalide (nombre requis).", fg=COLORS['danger'])
            return None
        return mat, nom, droit

    def _set_user_session(self):
        set_session_user(self.user['username'])

    def _do_insert(self):
        vals = self._get_form_values()
        if not vals:
            return
        mat, nom, droit = vals
        self._set_user_session()
        ok, msg = insert_inscription(mat, nom, droit)
        if ok:
            self.lbl_form_msg.config(text=msg, fg=COLORS['accent'])
            self._clear_form()
            self.refresh_table()
        else:
            self.lbl_form_msg.config(text=f"Erreur: {msg}", fg=COLORS['danger'])

    def _do_update(self):
        if not self._selected_matricule:
            self.lbl_form_msg.config(text="Sélectionnez d'abord un enregistrement.", fg=COLORS['danger'])
            return
        vals = self._get_form_values()
        if not vals:
            return
        mat, nom, droit = vals
        self._set_user_session()
        ok, msg = update_inscription(mat, nom, droit)
        if ok:
            self.lbl_form_msg.config(text=msg, fg=COLORS['warning'])
            self.refresh_table()
        else:
            self.lbl_form_msg.config(text=f"Erreur: {msg}", fg=COLORS['danger'])

    def _do_delete(self):
        if not self._selected_matricule:
            self.lbl_form_msg.config(text="Sélectionnez d'abord un enregistrement.", fg=COLORS['danger'])
            return
        confirm = messagebox.askyesno("Confirmer la suppression",
                                      f"Supprimer l'inscription de '{self._selected_matricule}' ?")
        if not confirm:
            return
        self._set_user_session()
        ok, msg = delete_inscription(self._selected_matricule)
        if ok:
            self.lbl_form_msg.config(text=msg, fg=COLORS['accent'])
            self._clear_form()
            self.refresh_table()
        else:
            self.lbl_form_msg.config(text=f"Erreur: {msg}", fg=COLORS['danger'])

    def _clear_form(self):
        self.entry_matricule.delete(0, 'end')
        self.entry_nom.delete(0, 'end')
        self.entry_droit.delete(0, 'end')
        self._selected_matricule = None
        self.lbl_form_msg.config(text='')
