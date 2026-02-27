"""
Script de création de la base de données, des tables et des triggers MySQL
"""
from config.database import db


SQL_CREATE_DB = "CREATE DATABASE IF NOT EXISTS student_audit_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

SQL_CREATE_USERS = """
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'user') DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
"""

SQL_CREATE_INSCRIPTION = """
CREATE TABLE IF NOT EXISTS inscription (
    matricule VARCHAR(20) PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    droit_inscription DECIMAL(10,2) NOT NULL DEFAULT 0.00
) ENGINE=InnoDB;
"""

SQL_CREATE_AUDIT = """
CREATE TABLE IF NOT EXISTS audit_inscription (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type_action ENUM('INSERT','UPDATE','DELETE') NOT NULL,
    date_maj DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    matricule VARCHAR(20),
    nom VARCHAR(100),
    droit_ancien DECIMAL(10,2),
    droit_nouv DECIMAL(10,2),
    utilisateur VARCHAR(100) DEFAULT 'system'
) ENGINE=InnoDB;
"""

SQL_DROP_TRIGGER_INSERT = "DROP TRIGGER IF EXISTS trg_inscription_insert;"
SQL_DROP_TRIGGER_UPDATE = "DROP TRIGGER IF EXISTS trg_inscription_update;"
SQL_DROP_TRIGGER_DELETE = "DROP TRIGGER IF EXISTS trg_inscription_delete;"

SQL_TRIGGER_INSERT = """
CREATE TRIGGER trg_inscription_insert
AFTER INSERT ON inscription
FOR EACH ROW
BEGIN
    INSERT INTO audit_inscription (type_action, date_maj, matricule, nom, droit_ancien, droit_nouv, utilisateur)
    VALUES ('INSERT', NOW(), NEW.matricule, NEW.nom, NULL, NEW.droit_inscription, @current_user_app);
END;
"""

SQL_TRIGGER_UPDATE = """
CREATE TRIGGER trg_inscription_update
AFTER UPDATE ON inscription
FOR EACH ROW
BEGIN
    INSERT INTO audit_inscription (type_action, date_maj, matricule, nom, droit_ancien, droit_nouv, utilisateur)
    VALUES ('UPDATE', NOW(), NEW.matricule, NEW.nom, OLD.droit_inscription, NEW.droit_inscription, @current_user_app);
END;
"""

SQL_TRIGGER_DELETE = """
CREATE TRIGGER trg_inscription_delete
BEFORE DELETE ON inscription
FOR EACH ROW
BEGIN
    INSERT INTO audit_inscription (type_action, date_maj, matricule, nom, droit_ancien, droit_nouv, utilisateur)
    VALUES ('DELETE', NOW(), OLD.matricule, OLD.nom, OLD.droit_inscription, NULL, @current_user_app);
END;
"""


def setup_database():
    """Initialise la base de données complète"""
    import mysql.connector
    from config.database import DB_CONFIG

    # 1) Créer la DB si elle n'existe pas
    cfg_no_db = {k: v for k, v in DB_CONFIG.items() if k != 'database'}
    conn_init = mysql.connector.connect(**cfg_no_db)
    cur = conn_init.cursor()
    cur.execute(SQL_CREATE_DB)
    conn_init.commit()
    cur.close()
    conn_init.close()

    # 2) Créer les tables et triggers dans la DB
    conn = db.get_connection()
    cursor = conn.cursor()

    for sql in [SQL_CREATE_USERS, SQL_CREATE_INSCRIPTION, SQL_CREATE_AUDIT]:
        cursor.execute(sql)

    # Recréer les triggers
    for drop_sql in [SQL_DROP_TRIGGER_INSERT, SQL_DROP_TRIGGER_UPDATE, SQL_DROP_TRIGGER_DELETE]:
        cursor.execute(drop_sql)

    for trigger_sql in [SQL_TRIGGER_INSERT, SQL_TRIGGER_UPDATE, SQL_TRIGGER_DELETE]:
        cursor.execute(trigger_sql)

    conn.commit()
    cursor.close()
    print("[SETUP] Base de données initialisée avec succès (tables + triggers).")
