# ========================================================
# 3. GESTION DES COMPOSANTS (Stock pur)
# ========================================================

from flask import request
from flask_restful import Resource
from setting_db.model import Component, db
from setting_db.schemas import component_schema, components_schema





class ResourceComponentList(Resource):
    def get(self):
        tous_les_composants = Component.query.all()
        return components_schema.dump(tous_les_composants), 200

    def post(self):
        donnees = request.get_json()
        nouveau_composant = component_schema.load(donnees, session=db.session)
        db.session.add(nouveau_composant)
        db.session.commit()
        return {"message": "Composant ajouté au stock", "data": component_schema.dump(nouveau_composant)}, 201

class ResourceComponent(Resource):
    def put(self, id):
        """Pour mettre à jour la quantité en stock"""
        composant = Component.query.get(id)
        if not composant:
            return {"message": "Composant introuvable"}, 404
        
        donnees = request.get_json()
        if 'quantite_stock' in donnees:
            composant.quantite_stock = donnees['quantite_stock']
            
        db.session.commit()
        return {"message": "Stock mis à jour", "data": component_schema.dump(composant)}, 200

    def delete(self, id):
        composant = Component.query.get(id)
        if not composant:
            return {"message": "Composant introuvable"}, 404
        db.session.delete(composant)
        db.session.commit()
        return {"message": "Composant supprimé du stock"}, 200