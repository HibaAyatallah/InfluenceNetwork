# Présentation du Projet : InfluenceNetwork

---

## 1. Introduction
**Contexte :** L'explosion des réseaux sociaux, particulièrement Instagram, nécessite des outils d'analyse sophistiqués pour comprendre l'impact des créateurs.
**Le Projet :** InfluenceNetwork est une plateforme d'analyse d'influence sociale utilisant des bases de données orientées graphes pour cartographier et évaluer les relations entre influenceurs.
**Objectif :** Transformer des données brutes en une vision stratégique des communautés d'influence.

---

## 2. Méthodologie
**Approche :**
- **Développement :** Utilisation de Python et modèle SaaS.
  
- **Collecte :** Utilisation d'`instaloader` pour extraire les données Instagram.
- **Stockage Hybride :** Dualité entre SQLite (authentification) et Neo4j (données de réseau).
- **Analyse :** Algorithmes de théorie des graphes via `NetworkX`.
- **Visualisation :** Graphes dynamiques avec `D3.js` pour une exploration interactive.

---

## 3. Cahier des Charges
**Fonctionnalités Clés :**
- **Gestion des Profils :** Importation par @username, gestion du cache média.
- **Audit de Performance :** Statistiques en temps réel (followers, engagement).
- **Cartographie :** Visualisation des abonnements mutuels.
- **Evolution :** Système de "Snapshots" pour suivre la croissance temporelle.
- **Multi-utilisateur :** Isolation stricte des données par compte.

---

## 4. Conception
**Architecture des Données (Neo4j) :**
- **Nœuds :** Influenceur, Publication, Marque, Snapshot.
- **Relations :**
  - `[:FOLLOWS_INFLUENCER]` (Connexions réseau)
  - `[:A_PUBLIÉ]` (Activité)
  - `[:HAS_SNAPSHOT]` (Historique)
**Architecture Logicielle :** Clean Architecture avec Django comme orchestrateur central.

---

## 5. Résultats
**État Actuel :**
- ✅ Dashboard opérationnel avec métriques clés.
- ✅ Importation Instagram fluide et gestion des médias locaux.
- ✅ Visualisation interactive du réseau (Nodes/Edges).
- ✅ Système de scoring relatif basé sur la centralité dans le réseau.
- ✅ Historique des performances via graphiques d'évolution.

---

## 6. Perspectives d'Amélioration
- **Expansion :** Support de TikTok et YouTube.
- **IA :** Analyse de sentiments sur les commentaires des publications.
- **Reporting :** Export PDF automatisé pour les agences.
- **Performance :** Automatisation des mises à jour via Celery.
- **Social Listening :** Détection automatique des tendances émergentes.

---

## Conclusion
InfluenceNetwork offre une solution robuste pour décrypter la structure complexe de l'influence moderne, passant d'un simple suivi de chiffres à une analyse de réseau profonde.
