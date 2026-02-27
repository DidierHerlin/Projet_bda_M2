"""
Modèle Utilisateur - Requêtes d'authentification
"""
import hashlib
from config.database import db


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def register_user(username: str, password: str, role: str = 'user') -> tuple[bool, str]:
    """Enregistre un nouvel utilisateur. Retourne (success, message)."""
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute("SELECT id FROM utilisateurs WHERE username = %s", (username,))
        if cursor.fetchone():
            return False, "Ce nom d'utilisateur existe déjà."

        pwd_hash = _hash_password(password)
        cursor.execute(
            "INSERT INTO utilisateurs (username, password_hash, role) VALUES (%s, %s, %s)",
            (username, pwd_hash, role)
        )
        db.commit()
        return True, "Compte créé avec succès."
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        cursor.close()


def login_user(username: str, password: str) -> dict | None:
    """Vérifie les identifiants. Retourne le dict utilisateur ou None."""
    try:
        cursor = db.get_cursor(dictionary=True)
        pwd_hash = _hash_password(password)
        cursor.execute(
            "SELECT id, username, role FROM utilisateurs WHERE username = %s AND password_hash = %s",
            (username, pwd_hash)
        )
        user = cursor.fetchone()
        return user
    except Exception as e:
        print(f"[LOGIN ERROR] {e}")
        return None
    finally:
        cursor.close()


def get_all_users() -> list:
    """Retourne la liste de tous les utilisateurs."""
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute("SELECT id, username, role, created_at FROM utilisateurs ORDER BY id")
        return cursor.fetchall()
    except Exception:
        return []
    finally:
        cursor.close()
