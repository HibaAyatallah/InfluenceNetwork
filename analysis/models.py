from django.db import models
from neomodel import (
    StructuredNode, StringProperty, IntegerProperty, DateTimeProperty, 
    Relationship, RelationshipTo, RelationshipFrom, config, db
)
from datetime import datetime
from django.conf import settings

# 1. Configuration de la connexion à Neo4j
try:
    # Always set the neomodel URL from Django settings to avoid mismatches
    config.DATABASE_URL = settings.NEOMODEL_NEO4J_BOLT_URL
    # If a specific database name is provided, set it too (compatibility with various neomodel versions)
    if hasattr(settings, 'NEOMODEL_NEO4J_DATABASE'):
        try:
            config.DATABASE = settings.NEOMODEL_NEO4J_DATABASE
        except Exception:
            # best-effort: also try DEFAULT_DATABASE
            try:
                config.DEFAULT_DATABASE = settings.NEOMODEL_NEO4J_DATABASE
            except Exception:
                pass
except AttributeError:
    print("Erreur: NEOMODEL_NEO4J_BOLT_URL n'est pas configuré dans settings.py.")


# --- 2. Définition des Nœuds (Labels) ---

# analysis/models.py

# --- NOUVEAU NŒUD MARQUE ---
class Marque(StructuredNode):
    """ Représente une Marque avec laquelle l'influenceur collabore. Label: Marque. """
    nom = StringProperty(unique_index=True, required=True)
    # NOUVEAU : URL du logo de la marque
    logo_url = StringProperty(default='https://via.placeholder.com/150?text=Brand') 
    
    def __str__(self):
        return f"Marque: {self.nom}"


# analysis/models.py

class Publication(StructuredNode):
    id_post = StringProperty(unique_index=True)       # Nouveau : ID unique du post
    titre = StringProperty()
    photo_url = StringProperty()                       # Nouveau : Image du post
    localisation = StringProperty()                   # Nouveau : Ville/Lieu
    nombre_likes = IntegerProperty(default=0)         # Nouveau : Popularité

    # LIGNE CORRIGÉE : retirer l'argument `cardinality` qui provoquait
    # un comportement inattendu avec certaines versions de neomodel
    publie_par = RelationshipFrom('Influenceur', 'A_PUBLIÉ')
    
    def __str__(self):
        return f"Publication: {self.titre}"


class Influenceur(StructuredNode):
    """ Représente un Créateur de contenu. Label: Influenceur. """
    nom = StringProperty(index=True)
    username_insta = StringProperty(index=True) # Nouveau : pour le @username
    id_compte = StringProperty(index=True)            # Nouveau : ID numérique Insta
    categorie = StringProperty(index=True)
    photo_url = StringProperty()                       # Nouveau : URL de l'image de profil
    
    # User ownership
    user_id = StringProperty(index=True, required=True)  # Links to Django User ID

    # Instagram stats from API
    follower_count = IntegerProperty(default=0)        # Real Instagram follower count
    following_count = IntegerProperty(default=0)       # Real Instagram following count
    post_count = IntegerProperty(default=0)            # Real Instagram post count
    bio = StringProperty()                             # Instagram bio
    
    publications = RelationshipTo('Publication', 'A_PUBLIÉ')
    followers = RelationshipFrom('Follower', 'SUIT')
    
    # NOUVELLE RELATION : Relation sortante ::A_COLLABORÉ (vers une Marque)
    collaborations = RelationshipTo('Marque', 'A_COLLABORÉ')
    
    # Historical snapshots for analytics
    snapshots = RelationshipTo('InfluencerSnapshot', 'HAS_SNAPSHOT')
    
    # Network connections - who this influencer follows
    follows_influencer = RelationshipTo('Influenceur', 'FOLLOWS_INFLUENCER')
    
    # Track which connection pairs have been checked (to avoid re-checking)
    checked_connections = RelationshipTo('Influenceur', 'CHECKED_CONNECTION')

    def __str__(self):
        return f"Influenceur: {self.nom} ({self.categorie})"

    def get_nombre_followers(self):
        """ Calcule le nombre de relations entrantes ::SUIT. """
        # Utilise le gestionnaire de relation pour compter les followers
        try:
            return self.followers.count()
        except Exception:
            # fallback: materialiser et compter
            return len(list(self.followers))


class Follower(StructuredNode):
    """ Représente l'audience. Label: Follower. """
    nom = StringProperty(unique_index=True)

    # Relation sortante ::SUIT (vers un Influenceur) 
    suit = RelationshipTo('Influenceur', 'SUIT') 

    def __str__(self):
        return f"Follower: {self.nom}"


# NEW: Historical Snapshot for Analytics
class InfluencerSnapshot(StructuredNode):
    """Stores daily snapshots of influencer stats for historical tracking."""
    date = DateTimeProperty(default_now=True, index=True)
    follower_count = IntegerProperty(default=0)
    following_count = IntegerProperty(default=0)
    post_count = IntegerProperty(default=0)
    total_likes = IntegerProperty(default=0)
    
    # Relationship back to influencer
    influencer = RelationshipFrom('Influenceur', 'HAS_SNAPSHOT')
    
    def __str__(self):
        return f"Snapshot: {self.date}"