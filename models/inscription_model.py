"""
Modèle Inscription - Requêtes CRUD
"""
from config.database import db


def set_session_user(username: str):
    """Définit @current_user_app avant INSERT/UPDATE/DELETE."""
    db.set_user_session(username)


def get_all_inscriptions() -> list:
    cursor = None
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute(
            "SELECT matricule, nom, droit_inscription "
            "FROM inscription ORDER BY matricule"
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"[INSCRIPTION ERROR] get_all : {e}")
        return []
    finally:
        if cursor:
            cursor.close()


def get_inscription(matricule: str):
    cursor = None
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM inscription WHERE matricule = %s",
            (matricule,)
        )
        return cursor.fetchone()
    except Exception as e:
        print(f"[INSCRIPTION ERROR] get_one : {e}")
        return None
    finally:
        if cursor:
            cursor.close()


def insert_inscription(matricule: str, nom: str, droit: float) -> tuple:
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute(
            "INSERT INTO inscription (matricule, nom, droit_inscription) "
            "VALUES (%s, %s, %s)",
            (matricule, nom, droit)
        )
        db.commit()
        return True, "Inscription ajoutée avec succès."
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        if cursor:
            cursor.close()


def update_inscription(matricule: str, nom: str, droit: float) -> tuple:
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute(
            "UPDATE inscription SET nom=%s, droit_inscription=%s "
            "WHERE matricule=%s",
            (nom, droit, matricule)
        )
        db.commit()
        return True, "Inscription mise à jour."
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        if cursor:
            cursor.close()


def delete_inscription(matricule: str) -> tuple:
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute(
            "DELETE FROM inscription WHERE matricule=%s",
            (matricule,)
        )
        db.commit()
        return True, "Inscription supprimée."
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        if cursor:
            cursor.close()


def search_inscriptions(keyword: str) -> list:
    cursor = None
    try:
        cursor = db.get_cursor(dictionary=True)
        like = f"%{keyword}%"
        cursor.execute(
            "SELECT * FROM inscription "
            "WHERE matricule LIKE %s OR nom LIKE %s "
            "ORDER BY matricule",
            (like, like)
        )
        return cursor.fetchall()
    except Exception as e:
        print(f"[INSCRIPTION ERROR] search : {e}")
        return []
    finally:
        if cursor:
            cursor.close()