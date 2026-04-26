import os
import django
from neomodel import db

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

def wipe_neo4j():
    print("Wiping Neo4j database...")
    try:
        results, meta = db.cypher_query("MATCH (n) DETACH DELETE n")
        print("Successfully formatted Neo4j database (deleted all nodes and relationships).")
    except Exception as e:
        print(f"Error wiping Neo4j: {e}")

if __name__ == "__main__":
    wipe_neo4j()
