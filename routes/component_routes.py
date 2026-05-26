# ========================================================
# LES ROUTES DES COMPOSANTS (CRUD avec sécurité Stock)
# Fichier : routes/component_routes.py
# ========================================================

from flask import Blueprint, render_template, request, redirect, url_for
from setting_db.model import db, Component

component_blueprint = Blueprint('components_view', __name__)

# --- ROUTE 1 : AFFICHER LA PAGE DES COMPOSANTS ---
@component_blueprint.route('/enregistrement/composant', methods=['GET'])
def page_composant():
    composants = Component.query.all()
    return render_template('enregistrement_composant.html', composants=composants)


# --- ROUTE 2 : ENREGISTRER UN NOUVEAU COMPOSANT ---
@component_blueprint.route('/enregistrement/composant', methods=['POST'])
def enregistrer_composant():
    nom = request.form.get('nom')
    quantite_str = request.form.get('quantite_stock', '0')
    
    # Sécurité : Conversion propre et blocage du négatif
    try:
        quantite = int(quantite_str)
        if quantite < 0:
            quantite = 0
    except ValueError:
        quantite = 0

    nouveau_composant = Component(nom=nom.strip(), quantite_stock=quantite)
    
    try:
        db.session.add(nouveau_composant)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Erreur d'ajout de composant : {e}")
        
    return redirect(url_for('components_view.page_composant'))


# --- ROUTE 3 : SUPPRIMER UN COMPOSANT ---
@component_blueprint.route('/enregistrement/composant/supprimer/<int:id>', methods=['POST'])
def supprimer_composant(id):
    comp = Component.query.get(id)
    if comp:
        db.session.delete(comp)
        db.session.commit()
    return redirect(url_for('components_view.page_composant'))


# --- ROUTE 4 : PAGE MODIFIER LE COMPOSANT (VUE) ---
@component_blueprint.route('/enregistrement/composant/modifier/<int:id>', methods=['GET'])
def page_modifier_composant(id):
    comp = Component.query.get_or_404(id)
    return render_template('modifier_composant.html', composant=comp)


# --- ROUTE 5 : TRAITER LA MODIFICATION (Sécurité stock incluse) ---
@component_blueprint.route('/enregistrement/composant/modifier/<int:id>', methods=['POST'])
def modifier_composant(id):
    comp = Component.query.get_or_404(id)
    comp.nom = request.form.get('nom').strip()
    
    # Sécurité anti-négatif stricte à la modification
    try:
        quantite = int(request.form.get('quantite_stock', '0'))
        comp.quantite_stock = quantite if quantite >= 0 else 0
    except ValueError:
        comp.quantite_stock = 0

    db.session.commit()
    return redirect(url_for('components_view.page_composant'))