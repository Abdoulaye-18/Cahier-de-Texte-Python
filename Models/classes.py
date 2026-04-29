from Utils.database import get_connection
from mysql.connector import Error  # type: ignore


class Filiere:
    def __init__(self, id_filiere=None, nom_filiere="", description=""):
        self.id_filiere = id_filiere
        self.nom_filiere = nom_filiere
        self.description = description

    @staticmethod
    def creer(nom_filiere, description=""):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO filieres (nom_filiere, description) VALUES (%s, %s)",
                (nom_filiere, description)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] Création filière : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_toutes():
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM filieres")
            rows = cursor.fetchall()
            return [Filiere(r["id_filiere"], r["nom_filiere"], r.get("description", "")) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()


class Classe:
    def __init__(self, id_classe=None, nom_classe="", filiere="",
                 id_responsable=None, responsable_nom=""):
        self.id_classe = id_classe
        self.nom_classe = nom_classe
        self.filiere = filiere
        self.id_responsable = id_responsable
        self.responsable_nom = responsable_nom

    @staticmethod
    def creer(nom_classe, filiere="", id_responsable=None):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO classes (nom_classe, filiere, id_responsable) VALUES (%s, %s, %s)",
                (nom_classe, filiere, id_responsable)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] Création classe : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_toutes():
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT c.*,
                       CONCAT(u.prenom_user, ' ', u.nom_user) AS responsable_nom
                FROM classes c
                LEFT JOIN utilisateurs u ON c.id_responsable = u.id_user
            """)
            rows = cursor.fetchall()
            return [Classe(
                r["id_classe"], r["nom_classe"], r.get("filiere", ""),
                r["id_responsable"], r.get("responsable_nom", "")
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_par_responsable(id_responsable):
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM classes WHERE id_responsable=%s",
                (id_responsable,)
            )
            rows = cursor.fetchall()
            return [Classe(r["id_classe"], r["nom_classe"], r.get("filiere", ""),
                           id_responsable) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def supprimer(id_classe):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM classes WHERE id_classe=%s", (id_classe,))
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] : {e}")
            return False
        finally:
            cursor.close()
            conn.close()