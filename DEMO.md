DEMO — InfluenceNetwork

Objectif: démontrer rapidement que la pile fonctionne (Neo4j + Django + neomodel).

Étapes (à exécuter depuis la racine du projet, venv activé):

1) Démarrer Neo4j
- Si vous utilisez Neo4j Desktop : ouvrez Desktop et démarrez la DB.
- Si installé en service Windows : `Start-Service neo4j` (si disponible).

2) Peupler la base de test
```powershell
python analysis/insert_data.py
# Sortie attendue: messages de création des nœuds et relations
```

3) Lancer Django
```powershell
python manage.py migrate
python manage.py runserver 8000
# Ouvrir: http://127.0.0.1:8000/analysis/
```

4) Vérifier la page
- Vous devez voir : nombres totaux (followers/publications), Top 3 influenceurs, recommandations et la section "Audit d'Activité" pour `TechGuru` listant la publication "Revue du nouveau framework".

5) Commandes de diagnostic
```powershell
# tester la connexion Bolt
python test_conn.py
# voir le contenu du graphe via Django shell
python manage.py shell -c "from analysis.models import Follower, Influenceur, Publication; print([f.nom for f in Follower.nodes.all()])"
```

Résultats attendus
- `test_conn.py` -> `CONNECTED`
- Tableau de bord -> montre les publications de `TechGuru` et les recommandations.

Support
- Si la page affiche des erreurs, copiez la traceback complète et envoyez-la pour analyse.
