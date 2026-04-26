# Rapport de Projet - InfluenceNetwork

## 1. Introduction
Ce rapport présente l'état actuel du développement de la plateforme **InfluenceNetwork**. L'objectif du projet est de fournir un outil professionnel pour l'analyse des réseaux d'influenceurs Instagram en s'appuyant sur la puissance des bases de données orientées graphes (Neo4j).

## 2. Architecture Technique
Le projet repose sur une pile technologique hybride permettant de gérer à la fois des données structurées et des relations complexes.

### 2.1 Composants Logiciels
- **Backend** : Django 6.0 (Gestion des utilisateurs, routing, logique métier).
- **Base de Graphes** : Neo4j 5.x (Stockage des nœuds influenceurs et des relations d'abonnement).
- **Collecte de Données** : Instaloader & Intégration API (Extraction des profils et publications).
- **Analyse de Réseau** : NetworkX (Calcul de centralité et scores d'influence).
- **Frontend** : Dashboard interactif utilisant D3.js pour la visualisation des graphes.

### 2.2 Modèle de Données (Graph Schema)
Le cœur de l'application est modélisé comme suit :

```mermaid
graph TD
    User[Django User] --- Influenceur
    Influenceur -- "A_PUBLIÉ" --> Publication
    Influenceur -- "FOLLOWS_INFLUENCER" --> Influenceur
    Influenceur -- "A_COLLABORÉ" --> Marque
    Influenceur -- "HAS_SNAPSHOT" --> Snapshot[InfluencerSnapshot]
```

## 3. Réalisations Techniques

### 3.1 Intégration Instagram en Temps Réel
Nous avons implémenté un service (`InstagramService`) capable de :
- Rechercher un profil par son username.
- Extraire les métriques clés (Followers, Bio, Post count).
- Télécharger les images de profil et de posts localement pour optimiser le temps de chargement et l'affichage.

### 3.2 Visualisation des Graphes
La "Network View" transforme les données de Neo4j en une carte interactive :
- **Nodes** : Influenceurs (avec leurs photos).
- **Edges** : Liens d'abonnements détectés.
- **Interactivité** : Zoom, drag-and-drop et filtrage par catégorie.

### 3.3 Scoring d'Influence
Le score d'influence n'est pas une simple donnée brute mais un calcul pondéré :
- **Normalisation** : Comparaison du nombre de followers par rapport au maximum du réseau actuel.
- **Potentiel** : Intégration des données de likes récents pour évaluer l'engagement réel au-delà de la taille de l'audience.

## 4. État d'Avancement
| Fonctionnalité | État |
| :--- | :--- |
| Authentification multi-utilisateur | ✅ Opérationnel |
| Import Instagram par @username | ✅ Opérationnel |
| Graphique d'historique (Snapshots) | ✅ Opérationnel |
| Visualisation de réseau (D3.js) | ✅ Opérationnel |
| Détection automatique des liens | ⚠️ En cours (Rate limits) |
| Export PDF de rapport | 📅 Prévu |

## 5. Défis Relevés & Solutions
- **Limites d'API Instagram** : Mise en place d'un système de gestion des erreurs (RateLimitError) et stockage local des médias pour réduire les requêtes.
- **Synchronisation Django/Neo4j** : Utilisation de `neomodel` pour mapper les objets Python directement sur les nœuds de la base de données graphe.

## 6. Conclusion
InfluenceNetwork est aujourd'hui une plateforme fonctionnelle permettant de passer d'une simple liste d'influenceurs à une véritable compréhension structurelle de leur impact. La prochaine phase se concentrera sur l'automatisation de la détection des liens et l'extraction de rapports analytiques avancés.
