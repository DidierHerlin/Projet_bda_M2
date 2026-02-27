"""
Configuration de l'interface et constantes de l'application
"""

APP_TITLE = "Système de Gestion des Inscriptions Étudiantes"
APP_VERSION = "1.0.0"
WINDOW_SIZE = "1200x750"
LOGIN_WINDOW_SIZE = "450x650"

# Palette de couleurs
COLORS = {
    'primary': '#2C3E50',       # Bleu foncé (sidebar, header)
    'secondary': '#3498DB',     # Bleu vif (boutons principaux)
    'accent': '#1ABC9C',        # Vert turquoise (succès)
    'danger': '#E74C3C',        # Rouge (suppression, erreur)
    'warning': '#F39C12',       # Orange (modification)
    'light': '#ECF0F1',         # Gris clair (fond)
    'white': '#FFFFFF',
    'dark': '#2C3E50',
    'text': '#2C3E50',
    'text_light': '#7F8C8D',
    'border': '#BDC3C7',
    'sidebar_hover': '#34495E',
    'row_even': '#F8F9FA',
    'row_odd': '#FFFFFF',
    'header_table': '#2C3E50',
    'insert_color': '#D5F5E3',  # Vert clair pour insertions
    'update_color': '#FEF9E7',  # Jaune clair pour modifications
    'delete_color': '#FADBD8',  # Rouge clair pour suppressions
}

# Polices
FONTS = {
    'title': ('Helvetica', 20, 'bold'),
    'subtitle': ('Helvetica', 14, 'bold'),
    'heading': ('Helvetica', 12, 'bold'),
    'body': ('Helvetica', 11),
    'small': ('Helvetica', 9),
    'button': ('Helvetica', 11, 'bold'),
    'table_header': ('Helvetica', 11, 'bold'),
    'table_body': ('Helvetica', 10),
    'sidebar': ('Helvetica', 12),
    'logo': ('Helvetica', 16, 'bold'),
}

# Actions d'audit
AUDIT_ACTIONS = {
    'INSERT': 'INSERT',
    'UPDATE': 'UPDATE',
    'DELETE': 'DELETE'
}

# Messages
MESSAGES = {
    'login_success': "Connexion réussie !",
    'login_error': "Identifiants incorrects.",
    'register_success': "Compte créé avec succès !",
    'register_error': "Erreur lors de la création du compte.",
    'username_exists': "Ce nom d'utilisateur existe déjà.",
    'fields_required': "Tous les champs sont obligatoires.",
    'password_mismatch': "Les mots de passe ne correspondent pas.",
    'insert_success': "Étudiant ajouté avec succès.",
    'update_success': "Inscription mise à jour avec succès.",
    'delete_success': "Inscription supprimée.",
    'delete_confirm': "Voulez-vous vraiment supprimer cet enregistrement ?",
    'db_error': "Erreur de base de données : ",
    'no_selection': "Veuillez sélectionner un enregistrement.",
    'invalid_droit': "Le droit d'inscription doit être un nombre valide.",
}
