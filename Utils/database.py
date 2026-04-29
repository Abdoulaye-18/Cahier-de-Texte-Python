import mysql.connector  # type: ignore
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root",
    "database": "py_cahier_texte"
}

def get_connection():
    """Retourne une connexion active à MySQL."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[ERREUR DB] Impossible de se connecter : {e}")
        return None