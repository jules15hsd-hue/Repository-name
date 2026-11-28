import streamlit as st
import json
import requests
import difflib
import datetime
import ast
import operator
import re
from urllib.parse import quote
from sklearn.tree import DecisionTreeClassifier
            # 1. Chercher dans la mémoire
            reponse = chercher_dans_cerveau(message)

            if reponse is None:

                # 2. Identifier le mot demandé
                recherche = re.search(
                    r"(?:définition\s+de|définis\s+|"
                    r"que signifie|que veut dire|"
                    r"signification de|c'est quoi|"
                    r"c'est quoi le mot)\s+(.+)",
                    message_minuscule
                )

                if recherche:
                    mot = recherche.group(1).strip(" ?!.,;:")
                elif len(message.split()) == 1:
                    mot = message.strip(" ?!.,;:")
                else:
                    mot = None

                if mot:

                    # 3. Chercher dans le dictionnaire local
                    definition_locale = chercher_dictionnaire(mot)

                    if definition_locale:
                        reponse = (
                            f"📖 **{mot.capitalize()}**\n\n"
                            f"{definition_locale}\n\n"
                            "📚 Source : dictionnaire intégré."
                        )

                    else:
                        # 4. Chercher sur Internet
                        resultat = rechercher_definition(mot)

                        if resultat:
                            reponse = (
                                f"📖 **{resultat['mot'].capitalize()}**\n\n"
                            )

                            if resultat["nature"]:
                                reponse += f"*Nature : {resultat['nature']}*\n\n"

                            for i, definition in enumerate(resultat["definitions"], 1):
                                reponse += f"**{i}.** {definition}\n\n"

                            reponse += f"📚 Source : {resultat['source']}"

                        else:
                            reponse = (
                                f"Je n'ai pas trouvé de définition française "
                                f"fiable pour « {mot} »."
                            )

                else:
                    reponse = (
                        "Je ne connais pas encore la réponse. "
                        "Tu peux me l'apprendre ci-dessous !"
                    )
