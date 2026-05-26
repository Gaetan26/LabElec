import enum

class EtatMateriel(enum.Enum):
    DISPONIBLE = "disponible"
    EN_PANNE = "en_panne"
    MAINTENANCE = "maintenance"
    HS = "hors_service"

class StatutEmprunt(enum.Enum):
    EN_COURS = "en_cours"
    RETOURNE = "retourne"