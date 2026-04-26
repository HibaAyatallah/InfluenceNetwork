# Cahier des Charges - InfluenceNetwork

## 1. Présentation du Projet
**InfluenceNetwork** est une plateforme d'analyse d'influence sociale spécialisée dans l'écosystème Instagram. L'application permet aux utilisateurs (marques, agences ou analystes) de cartographier, suivre et évaluer l'impact des créateurs de contenu à travers des indicateurs basés sur les données réelles et la structure des réseaux sociaux.

### 1.1 Objectifs
- **Cartographier les relations** : Visualiser les connexions entre influenceurs pour identifier les réseaux et les communautés.
- **Auditer les performances** : Analyser les statistiques réelles (followers, engagement) via une intégration avec Instagram.
- **Calculer l'influence** : Utiliser des algorithmes de théorie des graphes pour mesurer la centralité et l'autorité d'un profil au sein d'un réseau spécifique.
- **Suivi Historique** : Enregistrer l'évolution des métriques (followers, likes) dans le temps via des "snapshots".

---

## 2. Spécifications Fonctionnelles

### 2.1 Gestion des Utilisateurs
- Inscription et connexion sécurisées.
- **Multi-utilisateur (Data Isolation)** : Chaque utilisateur gère son propre réseau d'influenceurs de manière isolée.

### 2.2 Gestion des Influenceurs
- **Import Instagram** : Ajout d'un influenceur par son nom d'utilisateur (@username).
- **Récupération Automatique** : Collecte automatique de la photo de profil, de la biographie et des statistiques (abonnés, abonnements, posts).
- **Gestion des Médias** : Téléchargement et stockage local des images de profil et des publications pour une consultation hors-ligne/optimisée.
- **Suppression Complète** : Nettoyage des données et des fichiers images associés lors de la suppression d'un profil.

### 2.3 Analyse et Statistiques (Audit)
- **Tableau de Bord (Dashboard)** : Vue d'ensemble montrant le nombre total d'influenceurs suivis et la portée (reach) globale.
- **Fiches Détails** :
    - Graphiques d'évolution (Followers / Likes).
    - Galerie des dernières publications avec nombre de likes par post.
    - Liste des marques collaboratrices.
- **Scoring d'Influence** : Calcul d'un score relatif basé sur la comparaison des followers au sein de la base de données de l'utilisateur.

### 2.4 Cartographie du Réseau (Graphes)
- **Visualisation Interactive** : Graphe dynamique (D3.js) montrant les influenceurs comme des nœuds et leurs relations comme des liens.
- **Détection Automatique des Connexions** : Script de détection des abonnements mutuels entre les influenceurs suivis.
- **Gestion Manuelle des Liens** : Possibilité d'ajouter ou de supprimer manuellement des relations entre deux profils.

---

## 3. Spécifications Techniques

### 3.1 Stack Technologique
- **Langage** : Python 3.x
- **Framework Web** : Django 6.0
- **Base de Données Graphe** : Neo4j (via le driver `neomodel`)
- **Base de Données Relationnelle** : SQLite (pour la gestion des utilisateurs Django)
- **Analyse de Réseau** : NetworkX
- **Interface Utilisateur** : HTML5, CSS3, JavaScript (D3.js pour les graphes, Chart.js pour les graphiques).

### 3.2 Architecture des Données (Neo4j)
- **Nœud `Influenceur`** : Stocke les métriques et informations de profil.
- **Nœud `Publication`** : Détails des posts (image, likes, titre).
- **Nœud `Marque`** : Entités collaboratrices.
- **Nœud `InfluencerSnapshot`** : Données historiques datées.
- **Relations** :
    - `(Influenceur)-[:A_PUBLIÉ]->(Publication)`
    - `(Influenceur)-[:FOLLOWS_INFLUENCER]->(Influenceur)`
    - `(Influenceur)-[:A_COLLABORÉ]->(Marque)`
    - `(Influenceur)-[:HAS_SNAPSHOT]->(InfluencerSnapshot)`

### 3.3 Intégrations Externes
- **Scraping/API** : Utilisation d'`instaloader` et potentiellement des services tiers (RapidAPI) pour la récupération des données Instagram en temps réel.
- **Gestion du Cache Médias** : Les images sont stockées dans le dossier `/media/` pour limiter les appels répétés aux serveurs de contenu d'Instagram.

---

## 4. Interface Utilisateur (Design)
- **Style** : Moderne, type "SaaS Dashboard".
- **Composants clés** :
  - Barre de recherche globale.
  - Cartes d'influenceurs avec badges de catégorie.
  - Graphiques radar ou barres de progression pour les scores d'influence.
  - Vue réseau plein écran responsive.

---

## 5. Roadmap / Évolutions Futures
- Support multi-plateforme (TikTok, YouTube).
- Analyse de sentiments sur les commentaires.
- Exports de rapports au format PDF/Excel.
- Automatisation périodique de la mise à jour des données (Celery/Cron).
