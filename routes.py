"""
routes.py - Toutes les routes de l'application Pizzeria
"""

from flask import render_template, request, redirect, url_for, flash


# ============================================
# ROUTES PUBLIQUES
# ============================================

def index():
    """Page d'accueil avec les deux boutons: Client et Livreur"""
    return render_template('index.html')


# ============================================
# ROUTES CLIENT
# ============================================

def commander():
    """Formulaire de commande pour les clients"""
    from models import Pizza
    
    if request.method == 'POST':
        from models import Client, Commande
        
        # Récupérer les informations du client
        nom = request.form.get('nom')
        telephone = request.form.get('telephone')
        adresse = request.form.get('adresse')
        
        # Vérifier si le client existe déjà par son téléphone
        client = Client.get_by_telephone(telephone)
        if not client:
            # Créer un nouveau client
            id_client = Client.create(nom, telephone, adresse)
        else:
            # Utiliser le client existant
            id_client = client['id_client']
        
        # Créer la commande
        id_commande = Commande.create(id_client)
        
        # Récupérer le nombre de pizzas commandées
        nb_pizzas = int(request.form.get('nb_pizzas', 1))
        
        # Créer chaque pizza de la commande
        for i in range(nb_pizzas):
            id_croute = request.form.get(f'croute_{i}')
            id_sauce = request.form.get(f'sauce_{i}')
            prix = float(request.form.get(f'prix_{i}', 15.99))
            garnitures = request.form.getlist(f'garnitures_{i}')
            
            # Convertir les IDs de garnitures en entiers
            garnitures = [int(g) for g in garnitures if g]
            
            # Créer la pizza avec ses garnitures
            Pizza.create(id_commande, id_croute, id_sauce, prix, garnitures)
        
        flash('Votre commande a été enregistrée avec succès! Merci!', 'success')
        return redirect(url_for('confirmation_commande', id_commande=id_commande))
    
    # GET - Afficher le formulaire
    croutes = Pizza.get_croutes()
    sauces = Pizza.get_sauces()
    garnitures = Pizza.get_garnitures()
    
    return render_template('client/commander.html', 
                         croutes=croutes, 
                         sauces=sauces, 
                         garnitures=garnitures)


def confirmation_commande(id_commande):
    """Page de confirmation après commande"""
    from models import Commande
    
    commande = Commande.get_by_id(id_commande)
    pizzas = Commande.get_pizzas(id_commande)
    
    if not commande:
        flash('Commande introuvable', 'danger')
        return redirect(url_for('index'))
    
    return render_template('client/confirmation.html', 
                         commande=commande, 
                         pizzas=pizzas)


# ============================================
# ROUTES LIVREUR
# ============================================

def dashboard_livreur():
    """Dashboard du livreur avec toutes les livraisons en attente"""
    from models import Livraison
    
    livraisons = Livraison.get_en_attente()
    
    return render_template('livreur/dashboard.html', 
                         livraisons=livraisons)


def details_livraison(id_commande):
    """Détails d'une commande spécifique pour le livreur"""
    from models import Commande
    
    commande = Commande.get_by_id(id_commande)
    pizzas = Commande.get_pizzas(id_commande)
    
    if not commande:
        flash('Commande introuvable', 'danger')
        return redirect(url_for('dashboard_livreur'))
    
    return render_template('livreur/details.html', 
                         commande=commande, 
                         pizzas=pizzas)


def update_statut_livraison(id_commande):
    """Mettre à jour le statut d'une commande"""
    from models import Livraison
    
    if request.method == 'POST':
        statut = request.form.get('statut')
        
        # Statuts valides
        statuts_valides = ['en_attente', 'en_preparation', 'en_livraison', 'livree', 'annulee']
        
        if statut not in statuts_valides:
            flash('Statut invalide', 'danger')
            return redirect(url_for('details_livraison', id_commande=id_commande))
        
        # Si le statut est "livree", utiliser la procédure stockée
        if statut == 'livree':
            Livraison.completer(id_commande)
            flash('Livraison complétée avec succès!', 'success')
        else:
            # Sinon, simplement mettre à jour le statut
            Livraison.update_statut(id_commande, statut)
            flash(f'Statut mis à jour: {statut}', 'success')
        
        return redirect(url_for('dashboard_livreur'))
    
    return redirect(url_for('details_livraison', id_commande=id_commande))


def liste_toutes_commandes():
    """Liste de toutes les commandes (historique complet)"""
    from models import Commande
    
    commandes = Commande.get_all()
    
    return render_template('livreur/toutes_commandes.html', 
                         commandes=commandes)


# ============================================
# ENREGISTREMENT DES ROUTES
# ============================================

def register_routes(app):
    """Fonction pour enregistrer toutes les routes dans l'application Flask"""
    
    # Route principale
    app.add_url_rule('/', 'index', index)
    
    # Routes client
    app.add_url_rule('/client/commander', 'commander', commander, methods=['GET', 'POST'])
    app.add_url_rule('/client/confirmation/<int:id_commande>', 'confirmation_commande', confirmation_commande)
    
    # Routes livreur (accès direct, pas d'authentification)
    app.add_url_rule('/livreur/dashboard', 'dashboard_livreur', dashboard_livreur)
    app.add_url_rule('/livreur/details/<int:id_commande>', 'details_livraison', details_livraison)
    app.add_url_rule('/livreur/update/<int:id_commande>', 'update_statut_livraison', update_statut_livraison, methods=['POST'])
    app.add_url_rule('/livreur/toutes-commandes', 'liste_toutes_commandes', liste_toutes_commandes)