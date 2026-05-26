# ========================================================
# LES ROUTES D'AUTHENTIFICATION (Version Corrigée par Nom)
# Fichier : routes/auth_routes.py
# ========================================================

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from setting_db.model import User
from werkzeug.security import check_password_hash

auth_blueprint = Blueprint('auth', __name__)

# --- ROUTE 1 : AFFICHER LA PAGE DE CONNEXION ---
@auth_blueprint.route('/login', methods=['GET'])
def login_page():
    # Si l'admin est déjà connecté, on l'envoie directement à l'accueil
    if session.get('is_admin'):
        return redirect(url_for('prets_view.page_prets'))
    return render_template('login.html')


# --- ROUTE 2 : TRAITER LE FORMULAIRE DE CONNEXION (Par Nom) ---
@auth_blueprint.route('/login', methods=['POST'])
def login_action():
    # CORRECTION : On récupère le "nom" envoyé par le formulaire HTML
    nom = request.form.get('nom')
    password = request.form.get('password')
    
    # CORRECTION : On cherche l'utilisateur par son NOM et son rôle d'administrateur
    user = User.query.filter_by(nom=nom, role='administrateur').first()
    
    # On vérifie si l'utilisateur existe et si le mot de passe haché correspond
    if user and check_password_hash(user.mot_de_passe, password):
        # On ouvre une session sécurisée pour l'admin
        session['is_admin'] = True
        session['admin_nom'] = user.nom
        return redirect(url_for('prets_view.page_prets'))
    else:
        # Message d'erreur si les identifiants sont faux
        flash("Nom d'utilisateur ou mot de passe incorrect !", "error")
        return redirect(url_for('auth.login_page'))


# --- ROUTE 3 : SE DÉCONNECTER ---
@auth_blueprint.route('/logout')
def logout_action():
    session.clear() # Vide la session
    return redirect(url_for('auth.login_page'))