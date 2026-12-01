# IRON SECTOR VR — Assets Guns

Les deux archives fournies par le propriétaire contiennent 50 modèles GLB de Polyy.AI sous licence CC0 1.0, avec un matériau PBR par modèle et deux textures PNG. Les modèles d'origine ont environ 40 000 à 67 000 triangles chacun.

Déposer ici les cinq archives préparées `guns_01_low.zip` à `guns_05_low.zip` (10 GLB par archive, textures redimensionnées en 512 × 512). Ne pas les décompresser dans GitHub. Les noms se terminent en `_low.zip` pour le script d'import; la géométrie d'origine n'a pas été décimée. Le script `ci/gun_skin_adapter.py` importe automatiquement ces fichiers lors de la compilation et prépare leur aperçu dans le casier avec les 108 skins. Aucun modèle binaire n'est inclus dans ce commit.

Le masquage des zones sombres des textures est heuristique : une séparation exacte des poignées et optiques nécessiterait des masques par modèle. L'équipement des modèles importés dans les mains et les performances réelles sur Quest restent à valider.

Source : Polyy, https://polyy.ai — CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/ .
