# ========================================================
# LES ROUTES CONFIGURATION (Catégories & Localisations)
# Fichier : routes/config_routes.py
# ========================================================

from flask import Blueprint, render_template, request, redirect, url_for
from setting_db.model import db, Categorie, Localisation

config_blueprint = Blueprint('config_view', __name__)

# --- ROUTE 1 : AFFICHER LA PAGE DE CONFIGURATION ---
@config_blueprint.route('/configuration', methods=['GET'])
def page_configuration():
    categories = Categorie.query.all()
    localisations = Localisation.query.all()
    return render_template(
        'configuration.html', 
        categories=categories, 
        localisations=localisations
    )


# --- ROUTE 2 : AJOUTER UNE CATÉGORIE ---
@config_blueprint.route('/configuration/categorie', methods=['POST'])
def ajouter_categorie():
    nom = request.form.get('nom')
    
    if nom and nom.strip() != "":
        nouvelle_cat = Categorie(nom=nom.strip())
        try:
            db.session.add(nouvelle_cat)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Erreur (Catégorie existe déjà ?) : {e}")
            
    return redirect(url_for('config_view.page_configuration'))


# --- ROUTE 3 : AJOUTER UNE LOCALISATION ---
@config_blueprint.route('/configuration/localisation', methods=['POST'])
def ajouter_localisation():
    etagere = request.form.get('etagere')
    niveau = request.form.get('niveau')
    
    if etagere and niveau:
        nouvelle_loc = Localisation(etagere=etagere.strip(), niveau=niveau.strip())
        try:
            db.session.add(nouvelle_loc)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Erreur (Contrainte d'unicité violée ?) : {e}")
            
    return redirect(url_for('config_view.page_configuration'))

# --- SUPPRIMER UNE CATÉGORIE ---
@config_blueprint.route('/configuration/categorie/supprimer/<int:id>', methods=['POST'])
def supprimer_categorie(id):
    cat = Categorie.query.get(id)
    if cat:
        try:
            db.session.delete(cat)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print("Impossible de supprimer : liée à un matériel existant.")
    return redirect(url_for('config_view.page_configuration'))

# --- PAGE MODIFIER UNE CATÉGORIE (VUE) ---
@config_blueprint.route('/configuration/categorie/modifier/<int:id>', methods=['GET'])
def page_modifier_categorie(id):
    cat = Categorie.query.get_or_404(id)
    return render_template('modifier_categorie.html', categorie=cat)

# --- TRAITER LA MODIFICATION CATÉGORIE ---
@config_blueprint.route('/configuration/categorie/modifier/<int:id>', methods=['POST'])
def modifier_categorie(id):
    cat = Categorie.query.get_or_404(id)
    cat.nom = request.form.get('nom')
    db.session.commit()
    return redirect(url_for('config_view.page_configuration'))


# --- SUPPRIMER UNE LOCALISATION ---
@config_blueprint.route('/configuration/localisation/supprimer/<int:id>', methods=['POST'])
def supprimer_localisation(id):
    loc = Localisation.query.get(id)
    if loc:
        try:
            db.session.delete(loc)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
    return redirect(url_for('config_view.page_configuration'))

# --- PAGE MODIFIER UNE LOCALISATION (VUE) ---
@config_blueprint.route('/configuration/localisation/modifier/<int:id>', methods=['GET'])
def page_modifier_localisation(id):
    loc = Localisation.query.get_or_404(id)
    return render_template('modifier_localisation.html', localisation=loc)

# --- TRAITER LA MODIFICATION LOCALISATION ---
@config_blueprint.route('/configuration/localisation/modifier/<int:id>', methods=['POST'])
def modifier_localisation(id):
    loc = Localisation.query.get_or_404(id)
    loc.etagere = request.form.get('etagere').strip()
    loc.niveau = request.form.get('niveau').strip()
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Erreur lors de la modification (doublon ?) : {e}")
        
    return redirect(url_for('config_view.page_configuration'))