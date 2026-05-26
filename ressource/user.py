# ========================================================
# 4. GESTION DES UTILISATEURS (Étudiants, Profs, Admins)
# ========================================================
from flask import request
from flask_restful import Resource
from setting_db.model import db,  User
from setting_db.schemas import user_schema, users_schema

class ResourceUserList(Resource):
#Gère la liste des utilisateurs, l'inscription et la RECHERCHE PAR NOM"""
    def get(self):
        """
        L'admin peut voir tout le monde OU chercher par nom.
        Exemple d'URL : /api/users?q=Wilson
        """
        # On regarde si l'admin a tapé un mot-clé dans la barre de recherche (?q=...)
        nom_recherche = request.args.get('q')
        
        if nom_recherche:
            # Recherche "intelligente" : elle trouve "Wilson" même si on tape juste "wil"
            # Le ilike ignore les majuscules/minuscules
            utilisateurs = User.query.filter(User.nom.ilike(f"%{nom_recherche}%")).all()
        else:
            # Si pas de recherche, on affiche toute la liste
            utilisateurs = User.query.all()
            
        return users_schema.dump(utilisateurs), 200

    def post(self):
        """L'admin inscrit un nouvel étudiant ou un collègue"""
        donnees = request.get_json()
        
        # Vérification si l'email existe déjà pour éviter les doublons
        email_existant = User.query.filter_by(email=donnees.get('email')).first()
        if email_existant:
            return {"message": "Un utilisateur avec cet email existe déjà"}, 400
            
        # Si c'est un étudiant, on vérifie aussi que son numéro de carte est unique
        if donnees.get('num_carte'):
            carte_existante = User.query.filter_by(num_carte=donnees.get('num_carte')).first()
            if carte_existante:
                return {"message": "Ce numéro de carte d'étudiant est déjà attribué"}, 400

        # Marshmallow valide et crée l'objet User
        nouvel_utilisateur = user_schema.load(donnees, session=db.session)
        db.session.add(nouvel_utilisateur)
        db.session.commit()
        
        return {
            "message": f"L'utilisateur {nouvel_utilisateur.nom} a été enregistré !", 
            "data": user_schema.dump(nouvel_utilisateur)
        }, 201


class ResourceUser(Resource):
    """Gère un utilisateur précis via son ID"""
    def get(self, id):
        utilisateur = User.query.get(id)
        if not utilisateur:
            return {"message": "Utilisateur introuvable"}, 404
        return user_schema.dump(utilisateur), 200

    def put(self, id):
        """Pour modifier les infos d'un étudiant (ex: s'il perd sa carte et qu'on lui en donne une nouvelle)"""
        utilisateur = User.query.get(id)
        if not utilisateur:
            return {"message": "Utilisateur introuvable"}, 404
            
        donnees = request.get_json()
        if 'nom' in donnees: utilisateur.nom = donnees['nom']
        if 'email' in donnees: utilisateur.email = donnees['email']
        if 'num_carte' in donnees: utilisateur.num_carte = donnees['num_carte']
        if 'role' in donnees: utilisateur.role = donnees['role']
        
        db.session.commit()
        return {"message": "Informations de l'utilisateur mises à jour", "data": user_schema.dump(utilisateur)}, 200

    def delete(self, id):
        """Pour supprimer un étudiant du système"""
        utilisateur = User.query.get(id)
        if not utilisateur:
            return {"message": "Utilisateur introuvable"}, 404
        db.session.delete(utilisateur)
        db.session.commit()
        return {"message": "L'utilisateur a été supprimé du système"}, 200