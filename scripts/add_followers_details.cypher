// 1. Assigner des PAYS aléatoires
MATCH (f:Follower)
WITH f, ["France", "USA", "UK", "Canada", "Maroc", "Espagne", "Japon"] AS pays_list
WITH f, pays_list, toInteger(rand() * size(pays_list)) AS index
SET f.pays = pays_list[index];

// 2. Assigner un AGE aléatoire (entre 18 et 50)
MATCH (f:Follower)
WITH f
SET f.age = 18 + toInteger(rand() * 32);

// 3. Assigner un SEXE aléatoire
MATCH (f:Follower)
WITH f, ["H", "F", "NB"] AS sexe_list
WITH f, sexe_list, toInteger(rand() * size(sexe_list)) AS index
SET f.sexe = sexe_list[index];

// 4. RETOURNER les résultats pour vérification
MATCH (f:Follower)
RETURN f.nom, f.pays, f.age, f.sexe LIMIT 20;
