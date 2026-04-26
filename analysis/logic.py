import requests
import networkx as nx
from .models import Influenceur, Publication
from .services.instagram_service import (
    InstagramService, 
    InstagramAPIError, 
    UserNotFoundError, 
    RateLimitError,
    APIUnavailableError
)


def fetch_and_save_insta_real(username: str, user_id: str) -> Influenceur:
    """
    Fetch Instagram profile data and save to Neo4j.
    
    Args:
        username: Instagram username (with or without @)
        user_id: Django User ID owner
        
    Returns:
        Influenceur node instance
        
    Raises:
        UserNotFoundError: If user doesn't exist on Instagram
        RateLimitError: If API rate limit exceeded
        APIUnavailableError: If API service is down
        InstagramAPIError: For other API errors
    """
    service = InstagramService()
    return service.fetch_and_save(username, user_id)

def calculer_scores_influence(user_id=None):
    """
    Calculate influence scores based on real Instagram follower counts.
    Score is relative to the max follower count in the database (filtered by user_id if provided).
    """
    if user_id:
        influenceurs = list(Influenceur.nodes.filter(user_id=user_id))
    else:
        influenceurs = list(Influenceur.nodes.all())
    
    if not influenceurs:
        return []
    
    # Get the max follower count for normalization
    max_followers = max(inf.follower_count or 0 for inf in influenceurs)
    
    scores = []
    for inf in influenceurs:
        followers = inf.follower_count or 0
        # Calculate score as percentage of max followers (capped at 100%)
        if max_followers > 0:
            score = min((followers / max_followers) * 100, 100)
        else:
            score = 0
        scores.append((inf, round(score, 1)))
    
    # Sort by score descending
    return sorted(scores, key=lambda x: x[1], reverse=True)

# Maintenir les anciennes fonctions si elles sont encore référencées ailleurs
# ou les définir comme des alias/proxies si nécessaire.
# Pour l'instant, je garde get_top_influenceurs et suggestion_followers_communs 
# car elles sont utilisées dans DashboardView.get mais ne sont pas redéfinies dans le snippet de l'utilisateur.
# Je vais les réintégrer pour ne pas casser le reste du code.

import neomodel

def get_top_influenceurs(top_n=3, user_id=None):
    """Get top influencers sorted by real Instagram follower count."""
    if user_id:
        all_influenceurs = list(Influenceur.nodes.filter(user_id=user_id))
    else:
        all_influenceurs = list(Influenceur.nodes.all())
        
    # Sort by real Instagram follower count
    sorted_inf = sorted(all_influenceurs, key=lambda x: x.follower_count or 0, reverse=True)
    return [(inf.follower_count or 0, inf) for inf in sorted_inf[:top_n]]

def suggestion_followers_communs(follower_nom):
    """
    Suggère des followers que 'follower_nom' ne suit pas encore.
    """
    query = """
    MATCH (me:Follower {nom: $nom})-[:SUIT]->(i:Influenceur)<-[:SUIT]-(other:Follower)
    WHERE me <> other
    RETURN DISTINCT other
    LIMIT 5
    """
    results, meta = neomodel.db.cypher_query(query, {'nom': follower_nom})
    return [row[0] for row in results]

def get_influenceur_publications(influenceur_nom):
    try:
        inf = Influenceur.nodes.get(nom=influenceur_nom)
        pubs = inf.publications.all()
        return inf, pubs
    except Influenceur.DoesNotExist:
        return None, None

# Alias pour la compatibilité si views.py appelle encore fetch_instagram_data
fetch_instagram_data = fetch_and_save_insta_real
