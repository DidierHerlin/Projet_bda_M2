"""
Configuration de la connexion à la base de données MySQL
"""
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'database': 'projet_bda_connexion',
    'user': 'root',
    'password': '',
    'charset': 'utf8mb4',
    'autocommit': False
}


class DatabaseConnection:
    """Gestionnaire de connexion MySQL (Singleton)"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = None
        return cls._instance

    def connect(self):
        try:
            if self._connection is None or not self._connection.is_connected():
                self._connection = mysql.connector.connect(**DB_CONFIG)
                print("[DB] Connexion établie.")
            return self._connection
        except Error as e:
            print(f"[DB ERROR] {e}")
            raise

    def get_connection(self):
        return self.connect()

    def get_cursor(self, dictionary=False):
        """
        Retourne TOUJOURS un nouveau curseur frais.
        Chaque appel crée un curseur indépendant.
        """
        conn = self.connect()
        # buffered=True évite les conflits entre curseurs
        return conn.cursor(dictionary=dictionary, buffered=True)

    def commit(self):
        if self._connection and self._connection.is_connected():
            self._connection.commit()

    def rollback(self):
        if self._connection and self._connection.is_connected():
            self._connection.rollback()

    def set_user_session(self, username: str):
        """Définit @current_user_app pour les triggers."""
        try:
            cursor = self._connection.cursor(buffered=True)
            cursor.execute("SET @current_user_app = %s", (username,))
            cursor.close()
        except Exception as e:
            print(f"[SESSION ERROR] {e}")

    def close(self):
        if self._connection and self._connection.is_connected():
            self._connection.close()
            print("[DB] Connexion fermée.")


# Instance globale
db = DatabaseConnection()