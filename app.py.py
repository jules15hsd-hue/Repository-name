
import streamlit as st
import json
import requests
import difflib
import datetime
import ast
import operator
import re
import base64
from urllib.parse import quote
from html import unescape
from sklearn.tree import DecisionTreeClassifier

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Mon Intelligence Artificielle",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Mon Intelligence Artificielle")
st.caption("Une IA avec mémoire, dictionnaire, machine learning et calculatrice.")

HEADERS = {"User-Agent": "MonIA-Dictionnaire/3.0"}
FICHIER_LOCAL = "dictionnaire.json"
FICHIER_GITHUB = "dictionnaire.json"

# ==========================================
# MEMOIRE DU CHATBOT
# ==========================================

if "cerveau" not in st.session_state:
    st.session_state.cerveau = {
        "bonjour": "Bonjour ! Comment vas-tu ?",
        "salut": "Salut ! Que puis-je faire pour toi ?",
        "comment vas-tu": "Très bien, merci ! Et toi ?",
        "qui es-tu": "Je suis une intelligence artificielle créée en Python.",
        "merci": "Avec plaisir !",
        "au revoir": "À bientôt !"
    }

if "historique" not in st.session_state:
    st.session_state.historique = []

# ==========================================
# CONNEXION GITHUB
# ==========================================

def configuration_github():
    try:
        return {
            "token": st.secrets["GITHUB_TOKEN"],
            "repo": st.secrets["GITHUB_REPO"],
            "branch": st.secrets.get("GITHUB_BRANCH", "main")
        }
    except Exception:
        return None


def url_github():
    config = configuration_github()

    if not config:
        return None

    return (
        "https://api.github.com/repos/"
        + config["repo"]
        + "/contents/"
        + FICHIER_GITHUB
    )


def entetes_github():
    config = configuration_github()

    return {
        "Authorization": f"Bearer {config['token']}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }


# ==========================================
# CHARGEMENT DU DICTIONNAIRE
# ==========================================

def charger_dictionnaire():

    url = url_github()

    if url:
        try:
            config = configuration_github()

            response = requests.get(
                url,
                headers=entetes_github(),
                params={"ref": config["branch"]},
                timeout=15
            )

            if response.status_code == 200:
                contenu = response.json()

                donnees = base64.b64decode(
                    contenu["content"]
                ).decode("utf-8")

                return json.loads(donnees)

            if response.status_code == 404:
                return {}

        except Exception:
            st.warning("Erreur lors du chargement depuis GitHub.")

    try:
        with open(FICHIER_LOCAL, "r", encoding="utf-8") as fichier:
            return json.load(fichier)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


dictionnaire = charger_dictionnaire()


# ==========================================
# SAUVEGARDE DU DICTIONNAIRE
# ==========================================

def sauvegarder_dictionnaire():

    contenu = json.dumps(
        dictionnaire,
        ensure_ascii=False,
        indent=4
    )

    try:
        with open(FICHIER_LOCAL, "w", encoding="utf-8") as fichier:
            fichier.write(contenu)
    except OSError:
        pass

    url = url_github()

    if not url:
        return False

    try:
        config = configuration_github()

        response = requests.get(
            url,
            headers=entetes_github(),
            params={"ref": config["branch"]},
            timeout=15
        )

        sha = None

        if response.status_code == 200:
            sha = response.json().get("sha")
        elif response.status_code != 404:
            return False

        donnees = {
            "message": "Mise à jour du dictionnaire de mon IA",
            "content": base64.b64encode(
                contenu.encode("utf-8")
            ).decode("utf-8"),
            "branch": config["branch"]
        }

        if sha:
            donnees["sha"] = sha

        sauvegarde = requests.put(
            url,
            headers=entetes_github(),
            json=donnees,
            timeout=30
        )

        return sauvegarde.status_code in (200, 201)

    except Exception:
        return False


# ==========================================
# NETTOYAGE DES ANCIENNES DEFINITIONS
# ==========================================

# Supprimer l'ancienne traduction anglaise incorrecte
ancienne_definition = dictionnaire.get("ornithorynque", "")

if "platypus" in str(ancienne_definition).lower():
    del dictionnaire["ornithorynque"]
    sauvegarder_dictionnaire()


# ==========================================
# RECHERCHE DANS LE DICTIONNAIRE
# ==========================================

def chercher_dictionnaire(mot):

    mot = mot.strip().lower()

    resultat = dictionnaire.get(mot)

    if resultat:
        return resultat

    correspondances = difflib.get_close_matches(
        mot,
        dictionnaire.keys(),
        n=1,
        cutoff=0.90
    )

    if correspondances:
        return dictionnaire[correspondances[0]]

    return None


# ==========================================
# NETTOYAGE DES DEFINITIONS
# ==========================================

def nettoyer_definition(texte):

    texte = re.sub(r"<[^>]+>", " ", str(texte))
    texte = unescape(texte)
    texte = re.sub(r"\s+", " ", texte).strip()

    return texte


# ==========================================
# RECHERCHE SUR INTERNET
# ==========================================

@st.cache_data(ttl=3600, show_spinner=False)
def rechercher_definition(mot):

    mot = re.sub(r"\s+", " ", mot.strip())

    if not mot or len(mot) > 100:
        return None

    # SOURCE 1 : WIKTIONNAIRE FRANCAIS

    try:
        url = (
            "https://fr.wiktionary.org/api/rest_v1/page/definition/"
            + quote(mot, safe="")
        )

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15
        )

        if response.status_code == 200:

            data = response.json()
            entrees = data.get("fr", [])
            definitions = []
            nature = ""

            for entree in entrees:

                nature = entree.get("partOfSpeech", nature)

                # Ne pas accepter les natures anglaises
                if nature.lower() in (
                    "noun", "verb", "adjective",
                    "adverb", "pronoun", "preposition"
                ):
                    nature = ""

                for sens in entree.get("definitions", []):

                    definition = nettoyer_definition(
                        sens.get("definition", "")
                    )

                    if not definition:
                        continue

                    if definition.lower() == "platypus":
                        continue

                    if definition not in definitions:
                        definitions.append(definition)

            if definitions:
                return {
                    "mot": mot,
                    "definitions": definitions[:15],
                    "nature": nature,
                    "source": "Wiktionnaire français"
                }

    except (requests.RequestException, ValueError, TypeError):
        pass

    # SOURCE 2 : WIKTAPI

    try:
        url = (
            "https://api.wiktapi.dev/v1/fr/word/"
            + quote(mot, safe="")
        )

        response = requests.get(
            url,
            params={"lang": "fr"},
            headers=HEADERS,
            timeout=15
        )

        if response.status_code == 200:

            data = response.json()
            definitions = []
            nature = ""

            for entree in data.get("entries", []):

                if entree.get("lang_code", "").lower() != "fr":
                    continue

                nature = entree.get("pos", nature)

                for sens in entree.get("senses", []):

                    for definition in sens.get("glosses", []):

                        definition = nettoyer_definition(definition)

                        if not definition:
                            continue

                        if definition.lower() == "platypus":
                            continue

                        if definition not in definitions:
                            definitions.append(definition)

            if definitions:
                return {
                    "mot": mot,
                    "definitions": definitions[:15],
                    "nature": nature,
                    "source": "Wiktionnaire via WiktApi"
                }

    except (requests.RequestException, ValueError, TypeError):
        pass

    # SOURCE 3 : API CLASSIQUE DU WIKTIONNAIRE

    try:
        response = requests.get(
            "https://fr.wiktionary.org/w/api.php",
            params={
                "action": "query",
                "format": "json",
                "prop": "extracts",
                "explaintext": 1,
                "redirects": 1,
                "titles": mot
            },
            headers=HEADERS,
            timeout=15
        )

        if response.status_code == 200:

            pages = response.json().get(
                "query", {}
            ).get("pages", {})

            for page in pages.values():

                if "missing" in page:
                    continue

                texte = page.get("extract", "")

                match = re.search(
                    r"(?im)^Français\s*(?:\[modifier\])?\s*$",
                    texte
                )

                if not match:
                    continue

                partie_fr = texte[match.end():]
                definitions = []

                for ligne in partie_fr.splitlines():

                    ligne = ligne.strip()

                    if re.match(r"^#+\s+", ligne):

                        definition = re.sub(
                            r"^#+\s*", "", ligne
                        ).strip()

                        definition = nettoyer_definition(definition)

                        if (
                            definition
                            and definition not in definitions
                            and "platypus" not in definition.lower()
                        ):
                            definitions.append(definition)

                if definitions:
                    return {
                        "mot": page.get("title", mot),
                        "definitions": definitions[:15],
                        "nature": "",
                        "source": "Wiktionnaire français"
                    }

    except (requests.RequestException, ValueError, TypeError):
        pass

    return None


# ==========================================
# APPRENTISSAGE AUTOMATIQUE
# ==========================================

def apprendre_definition(resultat):

    mot = resultat["mot"].strip().lower()
    definitions = resultat.get("definitions", [])

    if not mot or not definitions:
        return False

    texte = ""

    if resultat.get("nature"):
        texte += f"Nature : {resultat['nature']}\n\n"

    for numero, definition in enumerate(definitions, 1):
        texte += f"{numero}. {definition}\n\n"

    dictionnaire[mot] = texte.strip()

    return sauvegarder_dictionnaire()


# ==========================================
# CERVEAU DU CHATBOT
# ==========================================

def chercher_dans_cerveau(question):

    question = question.lower().strip()

    if question in st.session_state.cerveau:
        return st.session_state.cerveau[question]

    correspondances = difflib.get_close_matches(
        question,
        st.session_state.cerveau.keys(),
        n=1,
        cutoff=0.82
    )

    if correspondances:
        return st.session_state.cerveau[correspondances[0]]

    return None


# ==========================================
# CALCULATRICE SECURISEE
# ==========================================

OPERATEURS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def calculer(expression):

    arbre = ast.parse(expression, mode="eval")

    def evaluer(noeud):

        if isinstance(noeud, ast.Expression):
            return evaluer(noeud.body)

        if isinstance(noeud, ast.Constant):
            if type(noeud.value) in (int, float):
                return noeud.value

        if isinstance(noeud, ast.BinOp):

            operation = OPERATEURS.get(type(noeud.op))

            if operation is None:
                raise ValueError("Opération interdite.")

            gauche = evaluer(noeud.left)
            droite = evaluer(noeud.right)

            if isinstance(noeud.op, ast.Pow) and abs(droite) > 100:
                raise ValueError("Exposant trop grand.")

            resultat = operation(gauche, droite)

            if abs(resultat) > 10**100:
                raise ValueError("Résultat trop grand.")

            return resultat

        if isinstance(noeud, ast.UnaryOp):

            operation = OPERATEURS.get(type(noeud.op))

            if operation:
                return operation(evaluer(noeud.operand))

        raise ValueError("Expression non autorisée.")

    return evaluer(arbre)


# ==========================================
# LES TROIS ONGLETS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "💬 Chatbot & Dictionnaire",
    "🤖 Machine Learning",
    "🧮 Calculatrice"
])


# ==========================================
# ONGLET 1 : CHATBOT
# ==========================================

with tab1:

    st.header("💬 Discute avec mon IA")

    question = st.text_input(
        "Écris ton message :",
        key="question_chat"
    )

    if st.button("Envoyer 🚀"):

        if question.strip():

            message = question.strip()
            message_minuscule = message.lower()

            if "heure" in message_minuscule:

                reponse = (
                    "Il est actuellement "
                    + datetime.datetime.now().strftime("%H:%M:%S")
                )

            elif "date" in message_minuscule:

                reponse = (
                    "Nous sommes le "
                    + datetime.datetime.now().strftime("%d/%m/%Y")
                )

            else:

                reponse = chercher_dans_cerveau(message)

                if reponse is None:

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

                        definition_locale = chercher_dictionnaire(mot)

                        if definition_locale:

                            reponse = (
                                f"📖 **{mot.capitalize()}**\n\n"
                                f"{definition_locale}\n\n"
                                "📚 Source : dictionnaire de mon IA."
                            )

                        else:

                            with st.spinner("Je cherche la définition..."):

                                resultat = rechercher_definition(mot)

                            if resultat:

                                reponse = (
                                    f"📖 **{resultat['mot'].capitalize()}**\n\n"
                                )

                                if resultat.get("nature"):
                                    reponse += (
                                        f"*Nature : {resultat['nature']}*\n\n"
                                    )

                                for i, definition in enumerate(
                                    resultat["definitions"], 1
                                ):
                                    reponse += f"**{i}.** {definition}\n\n"

                                reponse += f"📚 Source : {resultat['source']}"

                                sauvegarde = apprendre_definition(resultat)

                                if sauvegarde:
                                    reponse += (
                                        "\n\n💾 Mot enregistré dans mon dictionnaire !"
                                    )
                                else:
                                    reponse += (
                                        "\n\n⚠️ Définition trouvée, "
                                        "mais sauvegarde permanente indisponible."
                                    )

                            else:

                                reponse = (
                                    f"Je n'ai pas trouvé de définition fiable "
                                    f"pour « {mot} »."
                                )

                    else:

                        reponse = (
                            "Je ne connais pas encore cette réponse. "
                            "Tu peux me l'apprendre ci-dessous !"
                        )

            st.session_state.historique.append({
                "question": message,
                "reponse": reponse
            })

    # HISTORIQUE

    for discussion in reversed(st.session_state.historique):

        with st.chat_message("user"):
            st.write(discussion["question"])

        with st.chat_message("assistant"):
            st.markdown(discussion["reponse"])

    # APPRENTISSAGE MANUEL

    st.divider()
    st.subheader("🎓 Apprentissage de mon IA")

    with st.form("apprentissage"):

        nouvelle_question = st.text_input("Nouvelle question")
        nouvelle_reponse = st.text_area("Réponse à mémoriser")

        apprendre = st.form_submit_button("Apprendre 🧠")

        if apprendre:

            if nouvelle_question.strip() and nouvelle_reponse.strip():

                cle = nouvelle_question.strip().lower()

                st.session_state.cerveau[cle] = nouvelle_reponse.strip()

                st.success("Ton IA a appris cette réponse !")

            else:
                st.warning("Remplis les deux champs.")

    # VOIR LE DICTIONNAIRE

    with st.expander("📚 Voir mon dictionnaire"):

        st.write(f"Nombre de mots enregistrés : {len(dictionnaire)}")

        recherche_mot = st.text_input("Rechercher un mot")

        if recherche_mot.strip():

            definition = chercher_dictionnaire(recherche_mot)

            if definition:
                st.write(definition)
            else:
                st.info("Mot absent du dictionnaire.")

        if st.button("Afficher les 30 premiers mots"):
            for mot in sorted(dictionnaire.keys())[:30]:
                st.markdown(f"**{mot}** : {dictionnaire[mot]}")


# ==========================================
# ONGLET 2 : MACHINE LEARNING
# ==========================================

with tab2:

    st.header("🤖 Reconnaissance des fruits")

    st.write("Mon IA apprend à reconnaître une pomme ou une orange.")

    X = [
        [150, 0],
        [170, 0],
        [140, 0],
        [180, 0],
        [130, 1],
        [160, 1],
        [120, 1],
        [200, 1]
    ]

    y = [
        "Pomme", "Pomme", "Pomme", "Pomme",
        "Orange", "Orange", "Orange", "Orange"
    ]

    modele = DecisionTreeClassifier(random_state=42)
    modele.fit(X, y)

    poids = st.number_input(
        "Poids du fruit en grammes",
        min_value=1,
        max_value=1000,
        value=150
    )

    texture = st.selectbox(
        "Texture du fruit",
        ["Lisse", "Rugueuse"]
    )

    texture_num = 0 if texture == "Lisse" else 1

    if st.button("Reconnaître le fruit 🍎"):

        prediction = modele.predict([[poids, texture_num]])

        st.success(f"Mon IA pense que c'est une : {prediction[0]} !")

        st.caption(
            "Exercice pédagogique : ce modèle ne permet pas "
            "d'identifier réellement tous les fruits."
        )


# ==========================================
# ONGLET 3 : CALCULATRICE
# ==========================================

with tab3:

    st.header("🧮 Ma calculatrice")

    expression = st.text_input(
        "Entre ton calcul :",
        placeholder="Exemple : (25 + 15) * 2"
    )

    if st.button("Calculer 🔢"):

        try:

            if not expression.strip():
                raise ValueError("Entre un calcul.")

            resultat = calculer(expression)

            st.success(f"Résultat : {resultat}")

        except ZeroDivisionError:
            st.error("Impossible de diviser par zéro.")

        except Exception:
            st.error("Calcul invalide ou opération non autorisée.")
