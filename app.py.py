import streamlit as st
import json
import streamlit as st
import requests
import difflib
import datetime
import ast
import operator
import re
from urllib.parse import quote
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
st.caption("Une IA avec mémoire, dictionnaire français, machine learning et calculatrice.")

# ==========================================
# SESSION STATE : CERVEAU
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
    
# ==========================================
# CHARGEMENT DU DICTIONNAIRE LOCAL
# ==========================================

@st.cache_data
def charger_dictionnaire():

    try:
        with open("dictionnaire.json", "r", encoding="utf-8") as fichier:
            return json.load(fichier)

    except FileNotFoundError:
        return {}

    except json.JSONDecodeError:
        st.error("Le fichier dictionnaire.json contient une erreur.")
        return {}


dictionnaire = charger_dictionnaire()


def chercher_dictionnaire(mot):

    mot = mot.strip().lower()

    definition = dictionnaire.get(mot)

    if definition:
        return definition

    return None


if "historique" not in st.session_state:
    st.session_state.historique = []

# ==========================================
# DICTIONNAIRE FRANÇAIS
# ==========================================

HEADERS = {
    "User-Agent": (
        "MonIA-Dictionnaire/1.0 "
        "(application éducative Streamlit)"
    )
}


def nettoyer_mot(mot):
    return re.sub(r"\s+", " ", mot.strip())


@st.cache_data(ttl=86400, show_spinner=False)
def rechercher_definition(mot):
    """
    Recherche une définition française.
    Source principale : WiktApi.
    Source secondaire : API officielle du Wiktionnaire.
    """

    mot = nettoyer_mot(mot)

    if not mot or len(mot) > 100:
        return None

    # --------------------------------------
    # SOURCE 1 : WIKTAPI
    # --------------------------------------

    try:
        url = (
            "https://api.wiktapi.dev/v1/fr/word/"
            + quote(mot, safe="")
        )

        response = requests.get(
            url,
            params={"lang": "fr"},
            headers=HEADERS,
            timeout=12
        )

        if response.status_code == 200:
            data = response.json()
            definitions = []

            for entree in data.get("entries", []):
                langue = entree.get("lang_code", "")

                if langue.lower() != "fr":
                    continue

                for sens in entree.get("senses", []):
                    glosses = sens.get("glosses", [])

                    for definition in glosses:
                        if isinstance(definition, str):
                            definition = definition.strip()

                            if definition and definition not in definitions:
                                definitions.append(definition)

                if definitions:
                    nature = entree.get("pos", "")

                    return {
                        "mot": mot,
                        "definitions": definitions[:8],
                        "nature": nature,
                        "source": "Wiktionnaire via WiktApi"
                    }

    except (requests.RequestException, ValueError, TypeError):
        pass

    # --------------------------------------
    # SOURCE 2 : WIKTIONNAIRE
    # --------------------------------------

    try:
        url = "https://fr.wiktionary.org/w/api.php"

        params = {
            "action": "query",
            "format": "json",
            "prop": "extracts",
            "explaintext": 1,
            "redirects": 1,
            "titles": mot
        }

        response = requests.get(
            url,
            params=params,
            headers=HEADERS,
            timeout=12
        )

        if response.status_code == 200:
            data = response.json()

            pages = data.get("query", {}).get("pages", {})

            for page in pages.values():

                if "missing" in page:
                    continue

                texte = page.get("extract", "")

                # On isole la partie française.
                match = re.search(
                    r"(?im)^Français\s*(?:\[modifier\])?\s*$",
                    texte
                )

                if not match:
                    continue

                partie_fr = texte[match.end():]

                # On récupère les lignes de définition.
                definitions = []

                for ligne in partie_fr.splitlines():

                    ligne = ligne.strip()

                    # Les définitions Wiktionnaire commencent
                    # généralement par un ou plusieurs #.
                    if re.match(r"^#+\s+", ligne):
                        definition = re.sub(
                            r"^#+\s*", "", ligne
                        ).strip()

                        if definition and definition not in definitions:
                            definitions.append(definition)

                    # On limite la recherche à la section française.
                    if re.match(
                        r"^[A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ -]+\s*(?:\[modifier\])?\s*$",
                        ligne
                    ):
                        if ligne.lower().startswith(
                            ("anglais", "allemand", "espagnol", "italien")
                        ):
                            break

                if definitions:
                    return {
                        "mot": page.get("title", mot),
                        "definitions": definitions[:8],
                        "nature": "Voir les sens du mot",
                        "source": "Wiktionnaire"
                    }

    except (requests.RequestException, ValueError, TypeError):
        pass

    return None


# ==========================================
# RECHERCHE DANS LE CERVEAU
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
            operateur = OPERATEURS.get(type(noeud.op))

            if operateur is None:
                raise ValueError("Opération interdite.")

            gauche = evaluer(noeud.left)
            droite = evaluer(noeud.right)

            if isinstance(noeud.op, ast.Pow) and abs(droite) > 100:
                raise ValueError("Exposant trop grand.")

            resultat = operateur(gauche, droite)

            if abs(resultat) > 10**100:
                raise ValueError("Résultat trop grand.")

            return resultat

        if isinstance(noeud, ast.UnaryOp):
            operateur = OPERATEURS.get(type(noeud.op))

            if operateur is not None:
                return operateur(evaluer(noeud.operand))

        raise ValueError("Expression non autorisée.")

    return evaluer(arbre)


# ==========================================
# LES 3 ONGLETS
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

    st.caption(
        "Pose une question, demande une définition "
        "ou apprends-moi une nouvelle réponse."
    )

    question = st.text_input(
        "Écris ton message :",
        key="question_chat"
    )

    if st.button("Envoyer 🚀", key="envoyer_chat"):

        if question.strip():

            message = question.strip()
            message_minuscule = message.lower()

            # DATE ET HEURE
            if "heure" in message_minuscule:
                reponse = (
                    "Il est actuellement "
                    + datetime.datetime.now().strftime("%H:%M:%S")
                    + "."
                )

            elif "date" in message_minuscule:
                reponse = (
                    "Nous sommes le "
                    + datetime.datetime.now().strftime("%d/%m/%Y")
                    + "."
                )

            else:

                # 1. Chercher dans la mémoire.
                reponse = chercher_dans_cerveau(message)

                # 2. Chercher une définition si inconnue.
                if reponse is None:

                    # Comprendre les demandes du type :
                    # définition de sérendipité
                    # que signifie éphémère
                    # c'est quoi photosynthèse

                    recherche = re.search(
                        r"(?:définition\s+de|définis\s+|"
                        r"que signifie|que veut dire|"
                        r"signification de|c'est quoi|"
                        r"c'est quoi le mot)\s+(.+)",
                        message_minuscule
                    )

                    if recherche:

                        mot = recherche.group(1).strip(
                            " ?!.,;:"
                        )

                       definition_locale = chercher_dictionnaire(mot)

if definition_locale:
    reponse = (
        f"📖 **{mot.capitalize()}**\n\n"
        f"{definition_locale}\n\n"
        "📚 Source : dictionnaire intégré."
    )
else:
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
            f"Je n'ai pas trouvé de définition française fiable "
            f"pour « {mot} »."
        )

                        if resultat:

                            reponse = (
                                f"📖 **{resultat['mot'].capitalize()}**\n\n"
                            )

                            if resultat["nature"]:
                                reponse += (
                                    f"*Nature : {resultat['nature']}*\n\n"
                                )

                            for i, definition in enumerate(
                                resultat["definitions"], 1
                            ):
                                reponse += (
                                    f"**{i}.** {definition}\n\n"
                                )

                            reponse += (
                                f"📚 Source : {resultat['source']}"
                            )

                        else:
                            reponse = (
                                f"Je n'ai pas trouvé de définition "
                                f"française fiable pour « {mot} ».\n\n"
                                "Tu peux m'apprendre ce mot dans "
                                "la section Apprentissage !"
                            )

                    else:
                        reponse = (
                            "Je ne connais pas encore la réponse. "
                            "Tu peux me l'apprendre ci-dessous !"
                        )

            st.session_state.historique.append({
                "question": message,
                "reponse": reponse
            })

    # AFFICHAGE DES CONVERSATIONS

    for discussion in reversed(st.session_state.historique):

        with st.chat_message("user"):
            st.write(discussion["question"])

        with st.chat_message("assistant"):
            st.markdown(discussion["reponse"])

    # APPRENTISSAGE MANUEL

    st.divider()

    st.subheader("🎓 Apprentissage de mon IA")

    st.write(
        "Apprends une nouvelle réponse à ton intelligence artificielle."
    )

    with st.form("apprentissage"):

        nouvelle_question = st.text_input(
            "Nouvelle question"
        )

        nouvelle_reponse = st.text_area(
            "Réponse à mémoriser"
        )

        apprendre = st.form_submit_button(
            "Apprendre à mon IA 🧠"
        )

        if apprendre:

            if nouvelle_question.strip() and nouvelle_reponse.strip():

                cle = nouvelle_question.strip().lower()

                st.session_state.cerveau[cle] = (
                    nouvelle_reponse.strip()
                )

                st.success(
                    "Bravo ! Ton IA a appris une nouvelle réponse."
                )

            else:
                st.warning("Remplis les deux champs.")

    # MEMOIRE

    with st.expander("🧠 Voir le contenu de mon cerveau"):

        for cle, valeur in st.session_state.cerveau.items():
            st.markdown(f"**{cle}** : {valeur}")

        st.write(
            f"Nombre de réponses mémorisées : "
            f"{len(st.session_state.cerveau)}"
        )


# ==========================================
# ONGLET 2 : MACHINE LEARNING
# ==========================================

with tab2:

    st.header("🤖 Reconnaissance des fruits")

    st.write(
        "Mon IA apprend à reconnaître une pomme "
        "ou une orange selon son poids et sa texture."
    )

    # Données d'entraînement :
    # Texture : 0 = lisse ; 1 = rugueuse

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
        "Pomme",
        "Pomme",
        "Pomme",
        "Pomme",
        "Orange",
        "Orange",
        "Orange",
        "Orange"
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

        prediction = modele.predict([
            [poids, texture_num]
        ])

        st.success(
            f"Mon IA pense que c'est une : {prediction[0]} !"
        )

        st.caption(
            "Attention : ce modèle est un exercice pédagogique, "
            "pas un véritable système d'identification des fruits."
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
            st.error(
                "Calcul invalide ou opération non autorisée."
            )
