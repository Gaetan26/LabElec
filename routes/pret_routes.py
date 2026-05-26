# ========================================================
# LES ROUTES DES PRÊTS (100% Corrigées avec support Scan QR)
# Fichier : routes/pret_routes.py
# ========================================================

from flask import Blueprint, render_template, request, redirect, url_for
from setting_db.model import db, Pret, Materiel, User, Categorie, StatutEmprunt, EtatMateriel
from datetime import datetime

pret_blueprint = Blueprint('prets_view', __name__)

# --- ROUTE 1 : LA CONSOLE DES EMPRUNTS (Avec Filtre Catégorie) ---
@pret_blueprint.route('/', methods=['GET']) 
@pret_blueprint.route('/prets', methods=['GET'])
def page_prets():
    cat_filtre_id = request.args.get('categorie_id')
    
    prets = Pret.query.order_by(Pret.date_emprunt.desc()).all()
    utilisateurs = User.query.filter(User.role != 'administrateur').all()
    categories = Categorie.query.all()
    
    if cat_filtre_id and cat_filtre_id.isdigit():
        materiels = Materiel.query.filter_by(categorie_id=int(cat_filtre_id)).all()
    else:
        materiels = Materiel.query.all()
        
    return render_template(
        'prets.html',
        prets=prets,
        materiels=materiels,
        utilisateurs=utilisateurs,
        categories=categories,
        cat_filtre_id=int(cat_filtre_id) if (cat_filtre_id and cat_filtre_id.isdigit()) else None
    )


# --- ROUTE 2 : ACTIONNER UN EMPRUNT (Version corrigée) ---
@pret_blueprint.route('/prets/emprunter', methods=['POST'])
def emprunter_materiel():
    utilisateur_id = request.form.get('utilisateur_id')
    materiel_id = request.form.get('materiel_id')
    
    # 🎯 Correction ici : on utilise bien 'materiel_id'
    if not utilisateur_id or not materiel_id:
        return redirect(url_for('prets_view.page_prets'))

    mat = Materiel.query.get(materiel_id)
    
    # Sécurité absolue : On ne prête QUE si le matériel est DISPONIBLE
    if mat and mat.etat == EtatMateriel.DISPONIBLE:
        mat.etat = EtatMateriel.MAINTENANCE 
        
        nouveau_pret = Pret(
            utilisateur_id=int(utilisateur_id),
            materiel_id=mat.id,
            statut=StatutEmprunt.EN_COURS
        )
        db.session.add(nouveau_pret)
        db.session.commit()
    else:
        print("Erreur bloquée : Ce matériel n'est pas disponible pour un prêt !")

    return redirect(url_for('prets_view.page_prets'))

# --- ROUTE 3 : ACTIONNER UN RETOUR ---
@pret_blueprint.route('/prets/rendre/<int:pret_id>', methods=['POST'])
def retourner_materiel(pret_id):
    pret = Pret.query.get_or_404(pret_id)
    
    if pret.statut == StatutEmprunt.EN_COURS:
        pret.date_retour = datetime.now()
        pret.statut = StatutEmprunt.RETOURNE
        
        mat = Materiel.query.get(pret.materiel_id)
        if mat:
            # L'appareil revient au laboratoire, il redevient DISPONIBLE
            mat.etat = EtatMateriel.DISPONIBLE
            
        db.session.commit()

    return redirect(url_for('prets_view.page_prets'))