from flask_marshmallow import Marshmallow
from marshmallow import fields
from setting_db.model import  User, Categorie, Localisation, Materiel, Pret, Component


ma = Marshmallow()

# --------------------------------------------------------
# 1. Schéma Utilisateur
# --------------------------------------------------------
class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True
        include_relationships = False
        # Sécurité cruciale : on n'envoie JAMAIS le mot de passe sur l'API
        exclude = ('mot_de_passe',)

# --------------------------------------------------------
# 2. Schéma Catégorie
# --------------------------------------------------------
class CategorieSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Categorie
        load_instance = True

# --------------------------------------------------------
# 3. Schéma Localisation
# --------------------------------------------------------
class LocalisationSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Localisation
        load_instance = True

# --------------------------------------------------------
# 4. Schéma Matériel (avec gestion de l'Enum)
# --------------------------------------------------------
class MaterielSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Materiel
        load_instance = True
        include_fk = True  # Inclut automatiquement categorie_id et localisation_id dans le JSON
    
    # Extraction propre de la valeur textuelle de l'Enum (ex: "Disponible")
    etat = fields.Method("get_etat_value")

    def get_etat_value(self, obj):
        return obj.etat.value if obj.etat else None

# --------------------------------------------------------
# 5. Schéma Prêt (avec gestion de l'Enum)
# --------------------------------------------------------
class PretSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Pret
        load_instance = True
        include_fk = True  # Inclut automatiquement utilisateur_id et materiel_id dans le JSON
    
    # Extraction propre de la valeur textuelle de l'Enum (ex: "En cours")
    statut = fields.Method("get_statut_value")

    def get_statut_value(self, obj):
        return obj.statut.value if obj.statut else None

# --------------------------------------------------------
# 6. Schéma Composant
# --------------------------------------------------------
class ComponentSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Component
        load_instance = True

# Schémas pour un seul objet (ex: GET /api/user/1)
user_schema = UserSchema()
categorie_schema = CategorieSchema()
localisation_schema = LocalisationSchema()
materiel_schema = MaterielSchema()
pret_schema = PretSchema()
component_schema = ComponentSchema()

# Schémas pour les listes (ex: GET /api/materiels)
users_schema = UserSchema(many=True)
categories_schema = CategorieSchema(many=True)
localisations_schema = LocalisationSchema(many=True)
materiels_schema = MaterielSchema(many=True)
prets_schema = PretSchema(many=True)
components_schema = ComponentSchema(many=True)

