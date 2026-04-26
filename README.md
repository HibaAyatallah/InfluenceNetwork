# InfluenceNetwork — Analyse de Réseau d’Influenceurs

InfluenceNetwork est un projet académique développé en binôme.  
Il permet de visualiser et d’analyser un réseau composé d’influenceurs, de followers et de publications à l’aide d’une base de données orientée graphe.

L’objectif principal du projet est d’identifier les influenceurs les plus importants, d’analyser leurs relations et de proposer une vision claire de l’activité du réseau.

---

## Objectif du projet

Ce projet vise à mettre en place une application web permettant l’analyse d’un réseau d’influenceurs à travers Neo4j.

Le système permet de :

- Modéliser les relations entre influenceurs, followers et publications
- Visualiser les connexions entre les différents acteurs du réseau
- Identifier les influenceurs les plus actifs ou les plus importants
- Analyser l’activité des influenceurs
- Afficher les résultats dans un tableau de bord simple et clair

---

## Technologies utilisées

- Python
- Django
- Neo4j
- neomodel
- HTML / CSS
- Bolt Protocol : `bolt://localhost:7687`

---

## Structure du projet

```text
InfluenceNetwork/
│
├── analysis/
│   ├── models.py
│   ├── logic.py
│   ├── views.py
│   ├── insert_data.py
│   └── templates/
│       └── analysis/
│           └── dashboard.html
│
├── InfluenceNetwork/
│   └── settings.py
│
├── design/
│   └── graph.mmd
│
├── DEMO.md
├── README.md
└── manage.py
```

---

## Description des principaux fichiers

- `analysis/` : application Django principale du projet
- `analysis/models.py` : définition des modèles du graphe avec neomodel
- `analysis/logic.py` : fonctions d’analyse du réseau
- `analysis/views.py` : vues Django et gestion du tableau de bord
- `analysis/templates/analysis/dashboard.html` : interface d’affichage des résultats
- `analysis/insert_data.py` : script d’insertion des données de test
- `InfluenceNetwork/settings.py` : configuration du projet Django et de Neo4j
- `design/graph.mmd` : représentation du modèle du graphe
- `DEMO.md` : documentation liée à la démonstration du projet

---

## Modèles principaux

Le projet utilise trois entités principales :

- `Influenceur` : représente un influenceur dans le réseau
- `Follower` : représente un utilisateur qui suit un ou plusieurs influenceurs
- `Publication` : représente une publication créée par un influenceur

Les relations entre ces entités sont stockées et analysées dans Neo4j.

---

## Fonctionnalités principales

- Création et gestion d’un graphe d’influenceurs
- Gestion des relations entre influenceurs, followers et publications
- Analyse des influenceurs les plus importants
- Audit de l’activité des influenceurs
- Affichage des résultats dans un dashboard Django
- Insertion de données de test dans Neo4j
- Visualisation et exploitation des relations du graphe

---

## Prérequis

Avant de lancer le projet, assurez-vous d’avoir installé :

- Python 3.11 ou plus
- Neo4j Desktop ou Neo4j Server
- Git
- Un environnement virtuel Python

Les principales dépendances Python sont :

- `django`
- `neomodel`
- `neo4j`

---

## Installation

### 1. Cloner le projet

```powershell
git clone https://github.com/USERNAME/InfluenceNetwork.git
cd InfluenceNetwork
```

### 2. Créer un environnement virtuel

```powershell
python -m venv venv
```

### 3. Activer l’environnement virtuel

Sur Windows :

```powershell
.\venv\Scripts\Activate.ps1
```

Sur Linux / macOS :

```bash
source venv/bin/activate
```

### 4. Installer les dépendances

Si le fichier `requirements.txt` existe :

```powershell
pip install -r requirements.txt
```

Sinon :

```powershell
pip install django neomodel neo4j
```

---

## Configuration de Neo4j

Assurez-vous que Neo4j est lancé sur votre machine.

Vérifiez ensuite la configuration dans le fichier :

```text
InfluenceNetwork/settings.py
```

Exemple de configuration :

```python
NEOMODEL_NEO4J_BOLT_URL = "bolt://neo4j:mot_de_passe@localhost:7687"
NEOMODEL_NEO4J_DATABASE = "neo4j"
```

Remplacez `mot_de_passe` par le mot de passe de votre base Neo4j.

---

## Lancement du projet

Depuis la racine du projet, exécutez les commandes suivantes :

```powershell
python analysis/insert_data.py
python manage.py migrate
python manage.py runserver 8000
```

Ensuite, ouvrez le navigateur à l’adresse suivante :

```text
http://127.0.0.1:8000/analysis/
```

---

## Vérification de la connexion Neo4j

Pour vérifier la connexion avec Neo4j, vous pouvez lancer :

```powershell
python test_conn.py
```

Si la connexion fonctionne correctement, un message de confirmation sera affiché.

Vous pouvez aussi tester les fonctions d’analyse depuis le shell Django :

```powershell
python manage.py shell
```

Puis :

```python
from analysis.logic import get_top_influenceurs
```

---

## Notes techniques

- Les identifiants Neo4j sont configurés dans `settings.py` pour un usage en développement.
- Pour un environnement de production, il est recommandé d’utiliser des variables d’environnement.
- Le projet utilise `RelationshipTo` et `RelationshipFrom` pour représenter les relations entre les nœuds Neo4j.
- Certaines versions de `neomodel` peuvent nécessiter des ajustements dans la définition des relations.

---

## Auteurs

**Hiba Ayatallah & Manal Wassila**  
Étudiants en ingénierie – Intelligence Artificielle & Data  
EMSI Casablanca

---

## Contexte du projet

Ce projet a été réalisé dans un cadre académique afin d’appliquer les concepts des bases de données orientées graphe et de l’analyse de réseaux sociaux à travers une application web développée avec Django et Neo4j.