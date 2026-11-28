
import gzip
import json
import sqlite3
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

FICHIER_SOURCE = "frwiktionary.jsonl.gz"
FICHIER_BDD = "dictionnaire.db"

source = Path(FICHIER_SOURCE)

if not source.exists():
    print("ERREUR : fichier source introuvable.")
    raise SystemExit(1)

# ==========================================
# CREATION DE LA BASE DE DONNEES
# ==========================================

connexion = sqlite3.connect(FICHIER_BDD)
curseur = connexion.cursor()

curseur.execute("""
CREATE TABLE IF NOT EXISTS definitions (
    mot TEXT NOT NULL,
    nature TEXT,
    definition TEXT NOT NULL,
    UNIQUE(mot, nature, definition)
)
""")

curseur.execute("""
CREATE INDEX IF NOT EXISTS index_mot
ON definitions(mot)
""")

# ==========================================
# IMPORTATION DES MOTS
# ==========================================

nombre = 0
lignes = 0
lot = []

print("Début de la création du dictionnaire...")

with gzip.open(source, "rt", encoding="utf-8") as fichier:

    for ligne in fichier:

        lignes += 1

        try:
            entree = json.loads(ligne)

            # Garder uniquement les mots français
            if entree.get("lang_code") != "fr":
                continue

            mot = entree.get("word", "").strip().lower()

            if not mot:
                continue

            nature = entree.get("pos", "")

            for sens in entree.get("senses", []):

                glosses = sens.get("glosses", [])

                for definition in glosses:

                    if not isinstance(definition, str):
                        continue

                    definition = definition.strip()

                    if not definition:
                        continue

                    lot.append((
                        mot,
                        nature,
                        definition
                    ))

                    nombre += 1

            # Enregistrer régulièrement
            if len(lot) >= 5000:

                curseur.executemany("""
                    INSERT OR IGNORE INTO definitions
                    (mot, nature, definition)
                    VALUES (?, ?, ?)
                """, lot)

                connexion.commit()
                lot.clear()

            if lignes % 100000 == 0:
                print(
                    f"{lignes:,} entrées parcourues | "
                    f"{nombre:,} définitions trouvées"
                )

        except (json.JSONDecodeError, TypeError, AttributeError):
            continue

# Enregistrer les dernières définitions
if lot:
    curseur.executemany("""
        INSERT OR IGNORE INTO definitions
        (mot, nature, definition)
        VALUES (?, ?, ?)
    """, lot)

    connexion.commit()

# ==========================================
# STATISTIQUES
# ==========================================

curseur.execute("""
SELECT COUNT(DISTINCT mot)
FROM definitions
""")

total_mots = curseur.fetchone()[0]

curseur.execute("""
SELECT COUNT(*)
FROM definitions
""")

total_definitions = curseur.fetchone()[0]

connexion.close()

print("\nDICTIONNAIRE TERMINE !")
print(f"Nombre de mots : {total_mots:,}")
print(f"Nombre de définitions : {total_definitions:,}")
print(f"Fichier créé : {FICHIER_BDD}")
