from Utils.database import get_connection
from mysql.connector import Error  # type: ignore


class Utilisateur:
    def __init__(self, id_user=None, nom="", prenom="", email="", role="", statut=""):
        self.id_user = id_user
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.role = role
        self.statut = statut

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @staticmethod
    def authentifier(email, mot_de_passe):
        """Vérifie les identifiants et retourne l'utilisateur ou None."""
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM utilisateurs WHERE email=%s AND mot_de_passe=%s AND statut='VALIDE'",
                (email, mot_de_passe)
            )
            row = cursor.fetchone()
            if row:
                return Utilisateur(
                    id_user=row["id_user"],
                    nom=row["nom_user"],
                    prenom=row["prenom_user"],
                    email=row["email"],
                    role=row["role"],
                    statut=row["statut"]
                )
            return None
        except Error as e:
            print(f"[ERREUR] Authentification : {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def creer(nom, prenom, email, mot_de_passe, role):
        """Crée un nouvel utilisateur (EN_ATTENTE par défaut)."""
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO utilisateurs 
                (nom_user, prenom_user, email, mot_de_passe, role) 
                VALUES (%s, %s, %s, %s, %s)""",
                (nom, prenom, email, mot_de_passe, role)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] Création utilisateur : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_tous(role=None, statut=None):
        """Retourne la liste des utilisateurs."""
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            query = "SELECT * FROM utilisateurs WHERE 1=1"
            params = []
            if role:
                query += " AND role=%s"
                params.append(role)
            if statut:
                query += " AND statut=%s"
                params.append(statut)
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [Utilisateur(
                r["id_user"], r["nom_user"], r["prenom_user"],
                r["email"], r["role"], r["statut"]
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def valider_compte(user_id, statut="VALIDE"):
        """Valide ou rejette un compte."""
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE utilisateurs SET statut=%s WHERE id_user=%s",
                (statut, user_id)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def supprimer(user_id):
        """Supprime un utilisateur."""
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM utilisateurs WHERE id_user=%s", (user_id,))
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] : {e}")
            return False
        finally:
            cursor.close()
            conn.close()