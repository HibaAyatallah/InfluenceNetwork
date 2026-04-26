import os
import sys
import django

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'InfluenceNetwork.settings')
django.setup()

from analysis.models import Influenceur

def clean_duplicates():
    print("Checking for duplicates...")
    # Fetch all nodes
    all_nodes = Influenceur.nodes.all()
    name_map = {}
    
    for node in all_nodes:
        if node.nom in name_map:
            name_map[node.nom].append(node)
        else:
            name_map[node.nom] = [node]
            
    duplicates_found = False
    for name, nodes in name_map.items():
        if len(nodes) > 1:
            duplicates_found = True
            print(f"Found {len(nodes)} copies of '{name}'. Keeping one, deleting {len(nodes)-1}.")
            # Keep the first one, delete the rest
            for node_to_delete in nodes[1:]:
                try:
                    node_to_delete.delete()
                    print(f"Deleted a copy of '{name}'")
                except Exception as e:
                    print(f"Error deleting node: {e}")
    
    if not duplicates_found:
        print("No duplicates found.")

if __name__ == '__main__':
    clean_duplicates()
