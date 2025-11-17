"""
models.py - Accès aux données de la pizzeria
"""

from mysql.connector import Error
from database import get_db


# ============================================
# CLIENTS
# ============================================

class Client:

    @staticmethod
    def create(nom, telephone, adresse):
        """Créer un client et retourner son ID"""
        db = get_db()
        cursor = db.cursor()

        query = """
            INSERT INTO clients (nom, telephone, adresse)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (nom, telephone, adresse))
        db.commit()

        return cursor.lastrowid

    @staticmethod
    def get_by_telephone(telephone):
        """Récupérer un client par téléphone"""
        db = get_db()
        cursor = db.cursor(dictionary=True)

        query = "SELECT * FROM clients WHERE telephone = %s"
        cursor.execute(query, (telephone,))

        return cursor.fetchone()

    @staticmethod
    def get(id_client):
        """Récupérer un client par ID"""
        db = get_db()
        cursor = db.cursor(dictionary=True)

        query = "SELECT * FROM clients WHERE id_client = %s"
        cursor.execute(query, (id_client,))

        return cursor.fetchone()


# ============================================
# COMMANDES
# ============================================

class Commande:

    @staticmethod
    def create(id_client):
        """Créer une commande et retourner son ID"""
        db = get_db()
        cursor = db.cursor()

        query = "INSERT INTO commandes (id_client) VALUES (%s)"
        cursor.execute(query, (id_client,))
        db.commit()

        return cursor.lastrowid

    @staticmethod
    def get_by_id(id_commande):
        """Récupérer une commande + info client"""
        db = get_db()
        cursor = db.cursor(dictionary=True)

        query = """
            SELECT c.*, cl.nom, cl.telephone, cl.adresse
            FROM commandes c
            JOIN clients cl ON c.id_client = cl.id_client
            WHERE c.id_commande = %s
        """
        cursor.execute(query, (id_commande,))
        return cursor.fetchone()

    @staticmethod
    def get_all():
        """Récupérer toutes les commandes (vue)"""
        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute("SELECT * FROM vue_commandes_completes ORDER BY date_commande DESC")
        return cursor.fetchall()

    @staticmethod
    def get_pizzas(id_commande):
        """Liste des pizzas d'une commande"""
        db = get_db()
        cursor = db.cursor(dictionary=True)

        query = """
            SELECT p.*, 
                cr.nom_croute, 
                s.nom_sauce,
                (
                    SELECT GROUP_CONCAT(g.nom_garniture SEPARATOR ', ')
                    FROM pizza_garnitures pg
                    JOIN garnitures g ON pg.id_garniture = g.id_garniture
                    WHERE pg.id_pizza = p.id_pizza
                ) AS garnitures
            FROM pizzas p
            JOIN croutes cr ON p.id_croute = cr.id_croute
            JOIN sauces s ON p.id_sauce = s.id_sauce
            WHERE p.id_commande = %s
        """
        cursor.execute(query, (id_commande,))
        return cursor.fetchall()


# ============================================
# PIZZAS
# ============================================

class Pizza:

    @staticmethod
    def create(id_commande, id_croute, id_sauce, prix, garnitures):
        """Créer une pizza + ses garnitures"""
        db = get_db()
        cursor = db.cursor()

        # Insérer la pizza
        query = """
            INSERT INTO pizzas (id_commande, id_croute, id_sauce, prix)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (id_commande, id_croute, id_sauce, prix))
        id_pizza = cursor.lastrowid

        # Insérer les garnitures (max 4 géré par trigger)
        for g in garnitures:
            cursor.execute("""
                INSERT INTO pizza_garnitures (id_pizza, id_garniture)
                VALUES (%s, %s)
            """, (id_pizza, g))

        db.commit()
        return id_pizza

    @staticmethod
    def get_croutes():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM croutes")
        return cursor.fetchall()

    @staticmethod
    def get_sauces():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM sauces")
        return cursor.fetchall()

    @staticmethod
    def get_garnitures():
        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM garnitures")
        return cursor.fetchall()


# ============================================
# LIVRAISONS
# ============================================

class Livraison:

    @staticmethod
    def get_en_attente():
        """Livraisons générées par le trigger"""
        db = get_db()
        cursor = db.cursor(dictionary=True)

        query = """
            SELECT le.*, cl.nom, cl.telephone, cl.adresse, c.date_commande
            FROM livraisons_en_attente le
            JOIN commandes c ON le.id_commande = c.id_commande
            JOIN clients cl ON c.id_client = cl.id_client
            ORDER BY le.date_ajout DESC
        """
        cursor.execute(query)

        return cursor.fetchall()

    @staticmethod
    def update_statut(id_commande, statut):
        """Mettre à jour le statut (sans procédure)"""
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "UPDATE commandes SET statut = %s WHERE id_commande = %s",
            (statut, id_commande)
        )
        db.commit()

    @staticmethod
    def completer(id_commande):
        """Appeler la procédure stockée MySQL : completer_livraison"""
        db = get_db()
        cursor = db.cursor()

        cursor.callproc("completer_livraison", [id_commande])
        db.commit()
