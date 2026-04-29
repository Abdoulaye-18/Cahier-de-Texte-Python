from Utils.database import get_connection
from mysql.connector import Error  # type: ignore


class Seance:
    def __init__(self, id_seance=None, id_cours=None, id_enseignant=None,
                 date_seance=None, heure_debut=None, duree=0,
                 contenu="", observations="", statut="EN_ATTENTE",
                 commentaire_rejet="", cours_intitule="", enseignant_nom=""):
        self.id_seance = id_seance
        self.id_cours = id_cours
        self.id_enseignant = id_enseignant
        self.date_seance = date_seance
        self.heure_debut = heure_debut
        self.duree = duree
        self.contenu = contenu
        self.observations = observations
        self.statut = statut
        self.commentaire_rejet = commentaire_rejet
        self.cours_intitule = cours_intitule
        self.enseignant_nom = enseignant_nom

    @staticmethod
    def creer(id_cours, id_enseignant, date_seance, heure_debut, duree, contenu, observations=""):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO seances 
                (id_cours, id_enseignant, date_seance, heure_debut, duree, contenu, observations)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (id_cours, id_enseignant, date_seance, heure_debut, duree, contenu, observations))
            conn.commit()
            return True
        except Error as e:
            print(f"[ERREUR] Création séance : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def modifier(id_seance, date_seance, heure_debut, duree, contenu, observations):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE seances 
                SET date_seance=%s, heure_debut=%s, duree=%s, contenu=%s, observations=%s
                WHERE id_seance=%s AND statut='EN_ATTENTE'
            """, (date_seance, heure_debut, duree, contenu, observations, id_seance))
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"[ERREUR] Modification séance : {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def valider(id_seance):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE seances SET statut='VALIDEE' WHERE id_seance=%s",
                (id_seance,)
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
    def rejeter(id_seance, commentaire):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE seances SET statut='REJETEE', commentaire_rejet=%s WHERE id_seance=%s",
                (commentaire, id_seance)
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
    def get_par_enseignant(id_enseignant):
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT s.*, c.intitule AS cours_intitule
                FROM seances s
                JOIN cours c ON s.id_cours = c.id_cours
                WHERE s.id_enseignant = %s
                ORDER BY s.date_seance DESC
            """, (id_enseignant,))
            rows = cursor.fetchall()
            return [Seance(
                r["id_seance"], r["id_cours"], id_enseignant,
                r["date_seance"], r["heure_debut"], r["duree"],
                r["contenu"], r.get("observations", ""),
                r["statut"], r.get("commentaire_rejet", ""),
                r["cours_intitule"]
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
                SELECT s.*, c.intitule AS cours_intitule,
                       CONCAT(u.prenom_user, ' ', u.nom_user) AS enseignant_nom
                FROM seances s
                JOIN cours c ON s.id_cours = c.id_cours
                JOIN utilisateurs u ON s.id_enseignant = u.id_user
                WHERE c.id_classe = %s
                ORDER BY s.date_seance DESC
            """, (id_classe,))
            rows = cursor.fetchall()
            return [Seance(
                r["id_seance"], r["id_cours"], r["id_enseignant"],
                r["date_seance"], r["heure_debut"], r["duree"],
                r["contenu"], r.get("observations", ""),
                r["statut"], r.get("commentaire_rejet", ""),
                r["cours_intitule"], r["enseignant_nom"]
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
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
                SELECT s.*, c.intitule AS cours_intitule,
                       CONCAT(u.prenom_user, ' ', u.nom_user) AS enseignant_nom
                FROM seances s
                JOIN cours c ON s.id_cours = c.id_cours
                JOIN utilisateurs u ON s.id_enseignant = u.id_user
                ORDER BY s.date_seance DESC
            """)
            rows = cursor.fetchall()
            return [Seance(
                r["id_seance"], r["id_cours"], r["id_enseignant"],
                r["date_seance"], r["heure_debut"], r["duree"],
                r["contenu"], r.get("observations", ""),
                r["statut"], r.get("commentaire_rejet", ""),
                r["cours_intitule"], r["enseignant_nom"]
            ) for r in rows]
        except Error as e:
            print(f"[ERREUR] : {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def statistiques():
        conn = get_connection()
        if not conn:
            return {}
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT
                    COUNT(*) AS total,
                    SUM(statut='VALIDEE') AS validees,
                    SUM(statut='REJETEE') AS rejetees,
                    SUM(statut='EN_ATTENTE') AS en_attente,
                    SUM(duree) AS total_minutes
                FROM seances
            """)
            return cursor.fetchone() or {}
        except Error as e:
            print(f"[ERREUR] Stats : {e}")
            return {}
        finally:
            cursor.close()
            conn.close()