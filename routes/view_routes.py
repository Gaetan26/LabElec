# ========================================================
# LES ROUTES DU MATÉRIEL (Version Blindée et Sécurisée)
# Fichier : routes/view_routes.py
# ========================================================

import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, send_file
from setting_db.model import db, Materiel, Categorie, Localisation
from utils.qr_generator import generer_qr_materiel

view_blueprint = Blueprint('views', __name__)

# --- ROUTE 1 : AFFICHER LA PAGE PRINCIPALE (Avec Filtres) ---
@view_blueprint.route('/enregistrement', methods=['GET'])
def page_enregistrement():
    # On récupère le filtre de catégorie s'il existe
    cat_filtre_id = request.args.get('categorie_id', None)
    
    categories = Categorie.query.all()
    localisations = Localisation.query.all()
    
    # Filtrage dynamique sécurisé
    if cat_filtre_id and cat_filtre_id.isdigit():
        materiels = Materiel.query.filter_by(categorie_id=int(cat_filtre_id)).all()
    else:
        materiels = Materiel.query.all()
        cat_filtre_id = None  # Force à None si invalide ou vide

    return render_template(
        'enregistrement.html',
        materiels=materiels,
        categories=categories,
        localisations=localisations,
        cat_filtre_id=cat_filtre_id
    )


# --- ROUTE EXTRA : TÉLÉCHARGER LE QR CODE ---
@view_blueprint.route('/enregistrement/materiel/qr/<int:id>', methods=['GET'])
def telecharger_qr_materiel(id):
    mat = Materiel.query.get_or_404(id)
    
    # Génération du flux binaire de l'image
    fichier_image = generer_qr_materiel(mat.nom, mat.code_qr)
    nom_secure = f"qr_{secure_filename(mat.code_qr)}.png"
    
    return send_file(
        fichier_image,
        mimetype='image/png',
        as_attachment=True,
        download_name=nom_secure
    )


# --- ROUTE 2 : CRÉER UN MATÉRIEL ---
@view_blueprint.route('/enregistrement/materiel', methods=['POST'])
def enregistrer_materiel():
    nom = request.form.get('nom')
    code_qr = request.form.get('code_qr')
    categorie_id = request.form.get('categorie_id')
    localisation_id = request.form.get('localisation_id')
    
    image_url = "/static/images/default_device.png"

    fichier = request.files.get('image_fichier')
    if fichier and fichier.filename != '':
        nom_fichier_propre = secure_filename(fichier.filename)
        dossier_destination = os.path.join('static', 'images')
        os.makedirs(dossier_destination, exist_ok=True)
        
        chemin_sauvegarde = os.path.join(dossier_destination, nom_fichier_propre)
        fichier.save(chemin_sauvegarde)
        image_url = f"/static/images/{nom_fichier_propre}"

    nouveau = Materiel(
        nom=nom,
        code_qr=code_qr,
        categorie_id=int(categorie_id) if categorie_id else None,
        localisation_id=int(localisation_id) if localisation_id else None,
        image_url=image_url
    )

    db.session.add(nouveau)
    db.session.commit()
    return redirect(url_for('views.page_enregistrement'))


# --- ROUTE 3 : SUPPRIMER UN MATÉRIEL (Version corrigée à 100%) ---
@view_blueprint.route('/enregistrement/materiel/supprimer/<int:id>', methods=['POST'])
def supprimer_materiel(id):
    mat = Materiel.query.get(id)
    if mat:
        # 🎯 Correction : 'materiel_id' est le nom de la colonne (pas de deux-points devant !)
        db.session.execute(
            db.text("DELETE FROM prets WHERE materiel_id = :id"), 
            {"id": id}
        )
        
        # Maintenant, SQLite accepte la suppression du matériel sans broncher
        db.session.delete(mat)
        db.session.commit()
        
    return redirect(url_for('views.page_enregistrement'))

# --- ROUTE 4 : PAGE MODIFIER LE MATÉRIEL (VUE) ---
@view_blueprint.route('/enregistrement/materiel/modifier/<int:id>', methods=['GET'])
def page_modifier_materiel(id):
    mat = Materiel.query.get_or_404(id)
    categories = Categorie.query.all()
    localisations = Localisation.query.all()
    return render_template(
        'modifier_materiel.html',
        materiel=mat,
        categories=categories,
        localisations=localisations
    )


# --- ROUTE 5 : TRAITER LA MODIFICATION ---
@view_blueprint.route('/enregistrement/materiel/modifier/<int:id>', methods=['POST'])
def modifier_materiel(id):
    mat = Materiel.query.get_or_404(id)
    
    mat.nom = request.form.get('nom')
    mat.code_qr = request.form.get('code_qr')
    mat.categorie_id = int(request.form.get('categorie_id'))
    mat.localisation_id = int(request.form.get('localisation_id'))
    
    fichier = request.files.get('image_fichier')
    if fichier and fichier.filename != '':
        nom_fichier_propre = secure_filename(fichier.filename)
        dossier_destination = os.path.join('static', 'images')
        os.makedirs(dossier_destination, exist_ok=True)
        
        chemin_sauvegarde = os.path.join(dossier_destination, nom_fichier_propre)
        fichier.save(chemin_sauvegarde)
        mat.image_url = f"/static/images/{nom_fichier_propre}"
    elif not mat.image_url:
        mat.image_url = "/static/images/default_device.png"

    db.session.commit()
    return redirect(url_for('views.page_enregistrement'))