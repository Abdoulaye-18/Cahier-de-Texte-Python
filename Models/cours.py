from Utils.database import get_connection
from mysql.connector import Error  # type: ignore


class Cours:
    def __init__(self, id_cours=None, intitule="", volume_horaire=0,
                 id_enseignant=None, id_classe=None,
                 enseignant_nom="", classe_nom=""):
        self.id_cours = id_cours
        self.intitule = intitule
        self.volume_horaire = volume_horaire
        self.id_enseignant = id_enseignant
        self.id_classe = id_classe
        self.enseignant_nom = enseignant_nom
        self.classe_nom = classe_nom

    @staticmethod
    def creer(intitule, volume_horaire, id_enseignant, id_classe):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO cours (intitule, volume_horaire, id_enseignant, id_classe)
                VALUES (%s, %s, %s, %s)""",
                (intitule, volume_horaire, id_enseignant, id_classe)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] Création cours : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_tous():
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT c.*,
                       CONCAT(u.prenom_user, ' ', u.nom_user) AS enseignant_nom,
                       cl.nom_classe AS classe_nom
                FROM cours c
                LEFT JOIN utilisateurs u ON c.id_enseignant = u.id_user
                LEFT JOIN classes cl ON c.id_classe = cl.id_classe
            """)
            rows = cursor.fetchall()
            return [Cours(
                r["id_cours"], r["intitule"], r["volume_horaire"],
                r["id_enseignant"], r["id_classe"],
                r.get("enseignant_nom", ""), r.get("classe_nom", "")
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_par_enseignant(id_enseignant):
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT c.*, cl.nom_classe AS classe_nom
                FROM cours c
                LEFT JOIN classes cl ON c.id_classe = cl.id_classe
                WHERE c.id_enseignant = %s
            """, (id_enseignant,))
            rows = cursor.fetchall()
            return [Cours(
                r["id_cours"], r["intitule"], r["volume_horaire"],
                id_enseignant, r["id_classe"],
                classe_nom=r.get("classe_nom", "")
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_par_classe(id_classe):
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT c.*,
                       CONCAT(u.prenom_user, ' ', u.nom_user) AS enseignant_nom
                FROM cours c
                LEFT JOIN utilisateurs u ON c.id_enseignant = u.id_user
                WHERE c.id_classe = %s
            """, (id_classe,))
            rows = cursor.fetchall()
            return [Cours(
                r["id_cours"], r["intitule"], r["volume_horaire"],
                r["id_enseignant"], id_classe,
                enseignant_nom=r.get("enseignant_nom", "")
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def supprimer(id_cours):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM cours WHERE id_cours=%s", (id_cours,))
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] : {e}")
            return False
        finally:
            cursor.close()
            conn.close()