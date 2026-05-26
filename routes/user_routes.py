# ========================================================
# LES ROUTES UTILISATEURS (Filtrées sans les Admins)
# Fichier : routes/user_routes.py
# ========================================================

from flask import Blueprint, render_template, request, redirect, url_for
from setting_db.model import db, User

user_blueprint = Blueprint('users_view', __name__)

# --- ROUTE 1 : AFFICHER LA PAGE D'ENREGISTREMENT (Emprunteurs uniquement) ---
@user_blueprint.route('/enregistrement/utilisateur', methods=['GET'])
def page_user():
    # On cache STRICTEMENT les administrateurs de cette gestion courante
    emprunteurs = User.query.filter(User.role != 'administrateur').all()
    return render_template('enregistrement_user.html', utilisateurs=emprunteurs)


# --- ROUTE 2 : TRAITER LE FORMULAIRE ---
@user_blueprint.route('/enregistrement/utilisateur', methods=['POST'])
def enregistrer_utilisateur():
    nom = request.form.get('nom')
    email = request.form.get('email')
    role = request.form.get('role')
    num_carte = request.form.get('num_carte')

    # Nettoyage du champ optionnel si laissé vide
    if not num_carte or num_carte.strip() == "":
        num_carte = None

    # Sécurité renforcée : bloque toute tentative de forcer le rôle admin depuis cette route
    if role == 'administrateur':
        role = 'etudiant'

    nouvel_user = User(
        nom=nom,
        email=email,
        role=role,
        num_carte=num_carte,
        mot_de_passe=None # Aucun mot de passe ici, ce ne sont pas des admins
    )

    try:
        db.session.add(nouvel_user)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Erreur d'enregistrement (Email ou Carte déjà utilisé ?) : {e}")

    return redirect(url_for('users_view.page_user'))


# --- ROUTE 3 : SUPPRIMER UN EMPRUNTEUR ---
@user_blueprint.route('/enregistrement/utilisateur/supprimer/<int:id>', methods=['POST'])
def supprimer_utilisateur(id):
    user = User.query.get(id)
    # Protection double sécurité : impossible de supprimer un admin via cette route
    if user and user.role != 'administrateur':
        db.session.delete(user)
        db.session.commit()
    return redirect(url_for('users_view.page_user'))


# --- ROUTE 4 : PAGE MODIFIER EMPRUNTEUR (VUE) ---
@user_blueprint.route('/enregistrement/utilisateur/modifier/<int:id>', methods=['GET'])
def page_modifier_user(id):
    user = User.query.get_or_404(id)
    # Si c'est un admin par accident, on refuse l'accès pour le protéger
    if user.role == 'administrateur':
        return redirect(url_for('users_view.page_user'))
    return render_template('modifier_user.html', user=user)


# --- ROUTE 5 : TRAITER LA MODIFICATION ---
@user_blueprint.route('/enregistrement/utilisateur/modifier/<int:id>', methods=['POST'])
def modifier_utilisateur(id):
    user = User.query.get_or_404(id)
    
    if user.role != 'administrateur':
        user.nom = request.form.get('nom')
        user.email = request.form.get('email')
        user.role = request.form.get('role')
        user.num_carte = request.form.get('num_carte') or None
        db.session.commit()
        
    return redirect(url_for('users_view.page_user'))