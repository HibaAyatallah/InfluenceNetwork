# analysis/insert_data.py

import os
import sys
import django
from datetime import datetime

# Ajout du répertoire parent au chemin Python pour trouver 'InfluenceNetwork'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) 

# Configuration pour que le script puisse accéder aux modèles Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.models import Follower, Influenceur, Publication, Marque
from neomodel import db, config 

# CORRECTION : Utilisation de l'URL complète avec /neo4j pour la base de données
config.DATABASE_URL = 'bolt://neo4j:manal123@localhost:7687/neo4j'

def clean_database():
    """ Supprime tous les nœuds et relations. """
    print("Nettoyage de la base de données...")
    db.cypher_query("MATCH (n) DETACH DELETE n")
    print("Base de données Neo4j nettoyée.")

def create_initial_data():
    """ Insertion des nœuds et des relations (CRUD). """
    clean_database()

    print("\n--- 1. Création des Influenceurs (Nœuds Influenceur) ---")
    # Fournir `user_id` requis par le modèle Influenceur (utilisateur système par défaut)
    inf_tech = Influenceur(nom="TechGuru", categorie="Technologie", user_id="system").save()
    inf_food = Influenceur(nom="FoodLover", categorie="Cuisine", user_id="system").save()
    inf_mode = Influenceur(nom="StyleQueen", categorie="Mode", user_id="system").save()
    inf_voyage = Influenceur(nom="TravelNow", categorie="Voyage", user_id="system").save()
    print(f"Créé: {inf_tech.nom}, {inf_food.nom}, {inf_mode.nom}, {inf_voyage.nom}")

    print("\n--- 2. Création des Followers (Nœuds Follower) ---")
    f_manal = Follower(nom="Manal_Wassila").save()
    f_hiba = Follower(nom="Hiba_Ayatallah").save()
    f_user3 = Follower(nom="CuriousUser").save()
    f_user4 = Follower(nom="Newbie").save()
    print(f"Créé: {f_manal.nom}, {f_hiba.nom}, {f_user3.nom}, {f_user4.nom}")

    print("\n--- 3. Création des Relations :SUIT ---")
    f_manal.suit.connect(inf_tech)
    f_manal.suit.connect(inf_food)
    f_manal.suit.connect(inf_voyage)
    f_hiba.suit.connect(inf_food)
    f_hiba.suit.connect(inf_mode)
    f_hiba.suit.connect(inf_voyage)
    f_hiba.suit.connect(inf_tech)
    f_user3.suit.connect(inf_tech)
    f_user3.suit.connect(inf_food)
    f_user4.suit.connect(inf_food)
    print("Relation :SUIT créée entre les 4 Followers et 4 Influenceurs.")

    print("\n--- 4. Création des Publications et Relation :A_PUBLIÉ ---")
    
    # Données "Instagram-style"
    pub1 = Publication(
        titre="Revue Framework", 
        image_url="https://images.unsplash.com/photo-1461749280684-dccba630e2f6?w=400&h=400&fit=crop",
        caption="Découverte incroyable ! #coding #tech #dev",
        likes=120
    ).save()
    
    pub2 = Publication(
        titre="Pâtes Carbonara", 
        image_url="https://images.unsplash.com/photo-1612874742237-6526221588e3?w=400&h=400&fit=crop",
        caption="Le secret c'est le guanciale ! 🍝 #foodie #italian #yummy",
        likes=350
    ).save()
    
    pub3 = Publication(
        titre="Sunset au Maroc", 
        image_url="https://images.unsplash.com/photo-1539020140153-e479b8c22e70?w=400&h=400&fit=crop",
        caption="Couleurs magiques ce soir. 🌅 #travel #morocco #sunset",
        likes=890
    ).save()
    
    # Ajout de posts supplémentaires pour la grille Instagram de TechGuru
    pub_tech_2 = Publication(
        titre="Setup Minimaliste",
        image_url="https://images.unsplash.com/photo-1499951360447-b19be8fe80f5?w=400&h=400&fit=crop",
        caption="Clean desk, clear mind. 💻 #setup #workspace", 
        likes=245
    ).save()
    
    pub_tech_3 = Publication(
        titre="Nouveau Gadget",
        image_url="https://images.unsplash.com/photo-1550009158-9ebf69173e03?w=400&h=400&fit=crop",
        caption="Unboxing time! 📦 #tech #gadget #review",
        likes=180
    ).save()

    inf_tech.publications.connect(pub1)
    inf_tech.publications.connect(pub_tech_2)
    inf_tech.publications.connect(pub_tech_3)
    
    inf_food.publications.connect(pub2)
    inf_voyage.publications.connect(pub3)
    
    print(f"Publications créées: {pub1.titre}, {pub2.titre}, {pub3.titre}...")

    print("\n--- 5. Création des Marques (Nœuds Marque) ---")
    
    # Utilisation des nouveaux modèles
    from analysis.models import Marque

    # Logos
    marque_google = Marque(
        nom="Google", 
        logo_url="https://upload.wikimedia.org/wikipedia/commons/thumb/5/53/Google_%22G%22_Logo.svg/150px-Google_%22G%22_Logo.svg.png"
    ).save()
    
    marque_nestle = Marque(
        nom="Nestle", 
        logo_url="https://upload.wikimedia.org/wikipedia/en/thumb/f/f6/Nestl%C3%A9.svg/150px-Nestl%C3%A9.svg.png"
    ).save()
    
    marque_nike = Marque(
        nom="Nike", 
        logo_url="https://upload.wikimedia.org/wikipedia/commons/thumb/a/a6/Logo_NIKE.svg/150px-Logo_NIKE.svg.png"
    ).save()
    
    print(f"Créé: {marque_google.nom}, {marque_nestle.nom}, {marque_nike.nom}")

    print("\n--- 6. Création des Relations :A_COLLABORÉ ---")
    
    # Exemple de Collaborations
    inf_tech.collaborations.connect(marque_google)
    inf_food.collaborations.connect(marque_nestle)
    inf_mode.collaborations.connect(marque_nike)
    inf_tech.collaborations.connect(marque_nike) # TechGuru collabore aussi avec Nike
    
    print("Relations :A_COLLABORÉ créées.")

    print("\nInsertion des données initiale terminée.")
    # Ne pas fermer explicitement la connexion partagée du driver; laisser le processus se terminer proprement

if __name__ == '__main__':
    create_initial_data()