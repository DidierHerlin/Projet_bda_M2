from config.database import db

def get_all_audit(limit: int = 500) -> list:
    """Retourne tous les enregistrements d'audit."""
    cursor = None
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute(
            """SELECT
                    id,
                    type_action,
                    date_maj,
                    matricule,
                    nom,
                    droit_ancien,
                    droit_nouv,
                    COALESCE(utilisateur, 'system') AS utilisateur
               FROM audit_inscription
               ORDER BY id DESC
               LIMIT %s""",
            (limit,)
        )
        rows = cursor.fetchall()
        print(f"[AUDIT] get_all_audit → {len(rows)} ligne(s)")

        for r in rows:
            if r['date_maj']:
                r['date_maj'] = r['date_maj'].strftime('%d/%m/%Y %H:%M:%S')

        return rows

    except Exception as e:
        print(f"[AUDIT ERROR] get_all_audit : {e}")
        import traceback
        traceback.print_exc()
        return []
    finally:
        if cursor:
            cursor.close()


def get_audit_stats() -> dict:
    """Retourne nb INSERT, UPDATE, DELETE et total."""
    cursor = None
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute("""SELECT
                SUM(CASE WHEN type_action = 'INSERT' THEN 1 ELSE 0 END) AS nb_insertions,
                SUM(CASE WHEN type_action = 'UPDATE' THEN 1 ELSE 0 END) AS nb_modifications,
                SUM(CASE WHEN type_action = 'DELETE' THEN 1 ELSE 0 END) AS nb_suppressions,
                COUNT(*) AS total FROM audit_inscription""")
        row = cursor.fetchone()
        if row:
            # Convertir Decimal en int
            return {
                'nb_insertions':   int(row['nb_insertions']   or 0),
                'nb_modifications':int(row['nb_modifications'] or 0),
                'nb_suppressions': int(row['nb_suppressions']  or 0),
                'total':           int(row['total']            or 0),
            }
        return {
            'nb_insertions': 0, 'nb_modifications': 0,
            'nb_suppressions': 0, 'total': 0
        }
    except Exception as e:
        print(f"[AUDIT ERROR] get_audit_stats : {e}")
        return {
            'nb_insertions': 0, 'nb_modifications': 0,
            'nb_suppressions': 0, 'total': 0
        }
    finally:
        if cursor:
            cursor.close()


def get_dashboard_stats() -> dict:
    """Stats combinées pour le dashboard."""
    cursor = None
    try:
        cursor = db.get_cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total_etudiants FROM inscription")
        total_etudiants = cursor.fetchone()['total_etudiants']
        cursor.close()

        cursor = db.get_cursor(dictionary=True)
        cursor.execute("SELECT SUM(droit_inscription) AS total_droits FROM inscription")
        total_droits = cursor.fetchone()['total_droits'] or 0
        cursor.close()

        cursor = db.get_cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) AS total_users FROM utilisateurs")
        total_users = cursor.fetchone()['total_users']
        cursor.close()

        audit = get_audit_stats()

        cursor = db.get_cursor(dictionary=True)
        cursor.execute("""
            SELECT type_action, COUNT(*) AS nb, DATE(date_maj) AS jour
            FROM audit_inscription
            WHERE date_maj >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY type_action, jour ORDER BY jour""")
        activity = cursor.fetchall()
        cursor.close()

        cursor = db.get_cursor(dictionary=True)
        cursor.execute("""SELECT utilisateur, COUNT(*) AS nb_actions FROM audit_inscription GROUP BY utilisateur ORDER BY nb_actions DESC LIMIT 5""")
        top_users = cursor.fetchall()
        cursor.close()
        cursor = None

        return {
            'total_etudiants':  total_etudiants,
            'total_droits':     float(total_droits),
            'total_users':      total_users,
            'nb_insertions':    audit['nb_insertions'],
            'nb_modifications': audit['nb_modifications'],
            'nb_suppressions':  audit['nb_suppressions'],
            'total_actions':    audit['total'],
            'activity':         activity,
            'top_users':        top_users,
        }
    except Exception as e:
        print(f"[AUDIT ERROR] get_dashboard_stats : {e}")
        return {
            'total_etudiants': 0, 'total_droits': 0.0,
            'total_users': 0, 'nb_insertions': 0,
            'nb_modifications': 0, 'nb_suppressions': 0,
            'total_actions': 0, 'activity': [], 'top_users': [],
        }
    finally:
        if cursor:
            cursor.close()


def clear_audit() -> bool:
    """View pour table audit."""
    cursor = None
    try:
        cursor = db.get_cursor()
        cursor.execute("DELETE FROM audit_inscription")
        db.commit()
        return True
    except Exception as e:
        print(f"[AUDIT ERROR] clear_audit : {e}")
        db.rollback()
        return False
    finally:
        if cursor:
            cursor.close()