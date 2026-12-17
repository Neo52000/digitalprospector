# Démarrage du MVP

Python 3.11+, sans dépendance externe.

```sh
python prospector.py search "papeterie Chaumont"
python prospector.py list
python prospector.py export prospects.csv
python prospector.py exclude 123456789
python -m unittest -v
```

Import CSV UTF-8 séparé par des points-virgules : colonnes siren;name;city;activity. Ne pas importer de données dont la collecte ou l'utilisation est interdite. Les résultats sont des entreprises, pas des contacts personnels. Aucun envoi de messages. Les données restent dans SQLite local. L'interface graphique et le scoring restent à développer. Les tests réseau et la conformité opérationnelle doivent être validés avant usage commercial.
