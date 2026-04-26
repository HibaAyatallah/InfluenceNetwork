from analysis.models import Influenceur

print("Checking for duplicates...")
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
            node_to_delete.delete()
            print(f"Deleted a copy of '{name}'")

if not duplicates_found:
    print("No duplicates found.")
