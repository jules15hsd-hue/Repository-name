import base64
import streamlit as st
import json
import requests
import difflib
import datetime
import ast
import operator
import re
from urllib.parse import quote
from html import unescape
from sklearn.tree import DecisionTreeClassifier
from supabase import create_client
# ==========================================
# DESIGN SAINT-AVERTIN GPT
# ==========================================



st.markdown("""
<style>

/* FOND FUTURISTE */
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #153b29 0%, transparent 40%),
        radial-gradient(ellipse at 90% 100%, #102d20 0%, transparent 45%),
        #070d0a;
    color: #eafff0;
}

/* CONTENU PRINCIPAL */
.block-container {
    max-width: 1350px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* TITRES */
h1, h2, h3 {
    color: #62f5a1 !important;
    font-weight: 800 !important;
    letter-spacing: 1px;
    text-shadow: 0 0 14px #28d87555;
}

/* BARRE LATÉRALE */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b13, #07100b);
    border-right: 1px solid #236b43;
}

section[data-testid="stSidebar"] * {
    color: #e4ffed;
}

/* BOUTONS */
.stButton > button {
    background: linear-gradient(135deg, #123e27, #167c43);
    color: white;
    border: 1px solid #39d982;
    border-radius: 12px;
    padding: 11px 18px;
    font-weight: 700;
    box-shadow: 0 0 12px #25e87922;
    transition: all 0.25s ease;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #1b9c55, #32df80);
    color: #041009;
    border: 1px solid #7dffb1;
    box-shadow: 0 0 22px #38ed8b88;
    transform: translateY(-2px);
}

/* CHAMPS DE TEXTE */
.stTextInput input,
.stTextArea textarea {
    background: #101e16 !important;
    color: #eafff0 !important;
    border: 1px solid #286d46 !important;
    border-radius: 12px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border: 1px solid #52f59a !important;
    box-shadow: 0 0 12px #35df8055 !important;
}

/* CARTES ET CONTENEURS */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, #122219, #0b1510);
    border: 1px solid #245e3d;
    border-radius: 18px;
    box-shadow: 0 0 18px #1ad46c12;
}

/* ONGLETS SI ENCORE UTILISÉS */
.stTabs [data-baseweb="tab"] {
    background: #102016;
    border-radius: 10px 10px 0 0;
    color: #c6f5d6;
}

.stTabs [aria-selected="true"] {
    background: #1b633b !important;
    color: white !important;
}

/* MESSAGES */
div[data-testid="stAlert"] {
    background: #10251a;
    border: 1px solid #2e9b5b;
    border-radius: 14px;
}

/* SÉPARATEURS */
hr {
    border-color: #286344;
}

/* SCROLLBAR */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: #07100b;
}

::-webkit-scrollbar-thumb {
    background: #237b49;
    border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
    background: #4be58b;
}

/* ANIMATION DOUCE */
.stMarkdown, .stButton, [data-testid="stVerticalBlock"] {
    transition: 0.25s ease;
}

</style>
""", unsafe_allow_html=True)
# ==========================================
# NAVIGATION ET BOUTON RETOUR
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "Accueil"

if st.session_state.page != "Accueil":

    if st.button("← Retour à l'accueil", key="bouton_retour"):
        st.session_state.page = "Accueil"
        st.rerun()

# ==========================================
# CONNEXION A SUPABASE
# ==========================================

if "supabase_client" not in st.session_state:

    st.session_state.supabase_client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = st.session_state.supabase_client

# ==========================================
# HISTORIQUE DES CONVERSATIONS SUPABASE
# ==========================================

if "utilisateur" not in st.session_state:
    st.session_state.utilisateur = None


def enregistrer_conversation(question, reponse):

    utilisateur = st.session_state.utilisateur

    if utilisateur is None:
        return False

    supabase.table("historique_conversations").insert({
        "user_id": utilisateur.id,
        "question": question,
        "reponse": reponse
    }).execute()

    return True


def charger_conversations():

    utilisateur = st.session_state.utilisateur

    if utilisateur is None:
        return []

    resultat = (
        supabase.table("historique_conversations")
        .select("*")
        .eq("user_id", utilisateur.id)
        .order("created_at", desc=True)
        .execute()
    )

    return resultat.data or []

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

            elif response.status_code == 404:
                st.warning(
                    "GitHub : fichier dictionnaire.json introuvable (404)."
                )

            else:
                st.warning(
                    f"GitHub : erreur HTTP {response.status_code}. "
                    f"{response.text[:300]}"
                )

        except Exception as erreur:
            st.warning(
                f"Erreur de chargement GitHub : {erreur}"
            )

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

        if response.status_code != 200:
            return None

        data = response.json()

        definitions = []
        exemples = []
        traductions = []
        nature = ""
        prononciation = ""
        formes = []

        for entree in data.get("entries", []):

            nature = entree.get("pos", nature)

            for son in entree.get("sounds", []):

                if son.get("ipa") and not prononciation:
                    prononciation = son["ipa"]

            for sens in entree.get("senses", []):

                for definition in sens.get("glosses", []):

                    definition = nettoyer_definition(definition)

                    if definition and definition not in definitions:
                        definitions.append(definition)

                for exemple in sens.get("examples", []):

                    phrase = exemple.get("text", "")

                    if phrase and phrase not in exemples:
                        exemples.append(phrase)

            for traduction in entree.get("translations", []):

                langue = traduction.get("lang", "")
                mot_traduit = traduction.get("word", "")

                if langue and mot_traduit:
                    traductions.append(
                        langue + " : " + mot_traduit
                    )

            for forme in entree.get("forms", []):

                nom_forme = forme.get("form", "")

                if nom_forme and nom_forme not in formes:
                    formes.append(nom_forme)

        if not definitions:
            return None

        return {
            "mot": data.get("word", mot),
            "definitions": definitions[:15],
            "nature": nature,
            "prononciation": prononciation,
            "exemples": exemples[:5],
            "formes": formes[:10],
            "traductions": traductions[:15],
            "source": "Wiktionnaire via WiktApi"
        }

    except (requests.RequestException, ValueError, TypeError):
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

    if resultat.get("prononciation"):
        texte += (
            f"Prononciation : {resultat['prononciation']}\n\n"
        )

    if resultat.get("exemples"):
        texte += "Exemples :\n"

        for exemple in resultat["exemples"]:
            texte += f"- {exemple}\n"

        texte += "\n"

    if resultat.get("formes"):
        texte += "Autres formes :\n"

        for forme in resultat["formes"]:
            texte += f"- {forme}\n"

        texte += "\n"

    if resultat.get("traductions"):
        texte += "Traductions :\n"

        for traduction in resultat["traductions"]:
            texte += f"- {traduction}\n"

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
# LES cinq ONGLETS
# ==========================================



# ==========================================
# SAINT-AVERTIN GPT - ACCUEIL FUTURISTE
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "Accueil"
    # ==========================================
# IMAGE DE FOND
# ==========================================

try:
    with open("fond.jpg", "rb") as fichier:
        fond_base64 = base64.b64encode(fichier.read()).decode("utf-8")

    st.markdown(f"""
    <style>
    .stApp {{
        background:
            linear-gradient(
                rgba(3, 12, 7, 0.78),
                rgba(3, 12, 7, 0.88)
            ),
            url("data:image/jpeg;base64,{fond_base64}");

        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        background-repeat: no-repeat;
    }}
    </style>
    """, unsafe_allow_html=True)

except FileNotFoundError:
    st.warning("Image de fond introuvable.")

st.markdown("""
<style>

/* EN-TÊTE */
.sa-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 18px 22px;
    background: linear-gradient(110deg, #071b10, #123b25);
    border: 1px solid #269653;
    border-radius: 18px;
    margin-bottom: 30px;
    box-shadow: 0 0 22px #25e87922;
}

.sa-logo {
    color: #63f5a1;
    font-size: 27px;
    font-weight: 900;
    letter-spacing: 1px;
}

.sa-sub {
    color: #a4cbb2;
    font-size: 13px;
}

.sa-status {
    color: #62f5a1;
    border: 1px solid #35c979;
    border-radius: 30px;
    padding: 9px 14px;
    font-size: 12px;
    font-weight: bold;
}

/* BANNIÈRE D'ACCUEIL */
.sa-hero {
    text-align: center;
    padding: 42px 15px;
    margin-bottom: 28px;
    border-radius: 20px;
    background:
        radial-gradient(ellipse at 50% 100%, #176b3b66, transparent 65%),
        linear-gradient(130deg, #0b2115, #102d1c);
    border: 1px solid #247a49;
}

.sa-hero h1 {
    color: #ffffff;
    font-size: 38px;
    font-weight: 900;
    margin-bottom: 10px;
}

.sa-hero h1 span {
    color: #50ed91;
    text-shadow: 0 0 20px #35e87c88;
}

.sa-hero p {
    color: #b6d9c2;
    font-size: 16px;
}

.sa-hero-label {
    color: #65f5a1;
    font-weight: bold;
    letter-spacing: 2px;
    font-size: 12px;
}

/* CARTES */
.sa-card {
    background: linear-gradient(145deg, #143523, #09170f);
    border: 1px solid #27794a;
    border-radius: 18px;
    padding: 20px 10px;
    text-align: center;
    min-height: 205px;
    box-shadow: 0 0 15px #1ce87812;
}

.sa-card:hover {
    border-color: #62f5a1;
    box-shadow: 0 0 22px #35e98455;
}

.sa-icon {
    font-size: 42px;
    margin-bottom: 12px;
}

.sa-card h3 {
    color: #edfff3;
    font-size: 17px;
    margin: 5px 0;
}

.sa-card p {
    color: #a5c9b2;
    font-size: 12px;
}

/* BOUTONS DES CARTES */
.stButton > button {
    background: linear-gradient(120deg, #126b39, #19a956) !important;
    color: white !important;
    border: 1px solid #50ed91 !important;
    border-radius: 12px !important;
    font-weight: bold !important;
    box-shadow: 0 0 12px #2ce77b33;
}

.stButton > button:hover {
    background: #45e88b !important;
    color: #06140b !important;
    box-shadow: 0 0 22px #45e88b88;
}

/* BARRE COMPTE */
.sa-account {
    background: linear-gradient(100deg, #102c1c, #07170e);
    border: 1px solid #36b96c;
    border-radius: 50px;
    padding: 18px 25px;
    margin-top: 20px;
    color: #eafff0;
    font-size: 17px;
    font-weight: bold;
}

.sa-footer {
    text-align: center;
    color: #82b997;
    font-size: 12px;
    margin-top: 25px;
}

</style>
""", unsafe_allow_html=True)


if st.session_state.page == "Accueil":

    # EN-TÊTE
    st.markdown("""
    <div class="sa-header">
        <div>
            <div class="sa-logo">🌿 SAINT-AVERTIN GPT</div>
            <div class="sa-sub">Votre assistant IA local et intelligent</div>
        </div>
        <div class="sa-status">● SYSTÈME EN LIGNE</div>
    </div>
    """, unsafe_allow_html=True)

    # BIENVENUE
    st.markdown("""
    <div class="sa-hero">
        <div class="sa-hero-label">BIENVENUE SUR VOTRE ESPACE</div>
        <h1>SAINT-AVERTIN <span>GPT</span></h1>
        <p>Explorez, créez, apprenez... avec une IA responsable 🌿</p>
        <div class="sa-hero-label">QUE SOUHAITEZ-VOUS FAIRE ?</div>
    </div>
    """, unsafe_allow_html=True)

    # QUATRE CARTES
    cartes = [
        ("💬", "Assistant IA", "Discutez et posez vos questions.", "Assistant IA"),
        ("🎨", "Générateur d'images", "Créez des images grâce à l'IA.", "Générateur"),
        ("🧮", "Calculatrice", "Effectuez vos calculs rapidement.", "Calculatrice"),
        ("🖼️", "Galerie", "Retrouvez toutes vos créations.", "Galerie")
    ]

    colonnes = st.columns(4, gap="medium")

    for i, (icone, titre, description, page) in enumerate(cartes):

        with colonnes[i]:

            st.markdown(f"""
            <div class="sa-card">
                <div class="sa-icon">{icone}</div>
                <h3>{titre}</h3>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                "ACCÉDER →",
                key="nouvelle_carte_" + page,
                use_container_width=True
            ):
                st.session_state.page = page
                st.rerun()

    # BARRE MON COMPTE
    st.markdown("""
    <div class="sa-account">
        👤 &nbsp; MON COMPTE
        <span style="float:right;color:#62f5a1;">
            ESPACE PERSONNEL
        </span>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Accéder à mon compte →", key="accueil_compte"):
        st.session_state.page = "Compte"
        st.rerun()

    # PIED DE PAGE
    st.markdown("""
    <div class="sa-footer">
        SAINT-AVERTIN GPT · UNE IA AU SERVICE DE NOTRE COMMUNE
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# MEMOIRE DE LA GALERIE D'IMAGES
# ==========================================

if "galerie_images" not in st.session_state:
    st.session_state.galerie_images = []

# ==========================================
# ONGLET 1 : CHATBOT
# ==========================================

if st.session_state.page == "Assistant IA":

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

# Sauvegarde permanente dans Supabase
if st.session_state.utilisateur:

    try:
        enregistrer_conversation(message, reponse)

    except Exception as erreur:
        st.warning(
            "Impossible de sauvegarder cette conversation : "
            + str(erreur)
        )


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
# ONGLET 2 : GENERATEUR D'IMAGES IA
# ==========================================

if st.session_state.page == "Générateur":
    
    st.header("🎨 Générateur d'images IA")

    st.write("Crée tes propres images grâce à l'intelligence artificielle !")

    st.divider()

    description = st.text_area(
        "✏️ Décris l'image que tu souhaites créer :",
        placeholder="Exemple : Un dragon bleu qui vole au-dessus de Paris...",
        height=120
    )

    style = st.selectbox(
        "🎨 Choisis ton style artistique :",
        [
            "📸 Réaliste",
            "⛩️ Manga",
            "🧊 3D",
            "🖍️ Dessin animé"
        ]
    )

    styles = {
        "📸 Réaliste": (
            "Photorealistic photograph, realistic textures, "
            "natural lighting, highly detailed, no cartoon, no anime."
        ),
        "⛩️ Manga": (
            "Japanese manga anime illustration, 2D hand-drawn art, "
            "bold ink outlines, expressive characters, cel shading, "
            "not photorealistic, not 3D."
        ),
        "🧊 3D": (
            "High quality 3D CGI render, three-dimensional objects, "
            "detailed 3D materials, cinematic lighting, not a 2D drawing."
        ),
        "🖍️ Dessin animé": (
            "Colorful 2D cartoon illustration, animated movie style, "
            "simple shapes, bright colors, clean outlines, "
            "not photorealistic, not manga."
        )
    }

    st.divider()

    if st.button("✨ Générer mon image", use_container_width=True):

        if not description.strip():

            st.warning("Écris d'abord une description !")

        else:

            try:

                account_id = st.secrets["CLOUDFLARE_ACCOUNT_ID"]
                api_token = st.secrets["CLOUDFLARE_API_TOKEN"]

                url = (
                    f"https://api.cloudflare.com/client/v4/accounts/"
                    f"{account_id}/ai/run/@cf/black-forest-labs/flux-1-schnell"
                )

                headers = {
                    "Authorization": f"Bearer {api_token}",
                    "Content-Type": "application/json"
                }

                prompt_final = (
                    styles[style]
                    + " Image description: "
                    + description.strip()
                )

                donnees = {
                    "prompt": prompt_final,
                    "steps": 4
                }

                with st.spinner("🎨 Ton image est en cours de création..."):

                    response = requests.post(
                        url,
                        headers=headers,
                        json=donnees,
                        timeout=180
                    )

                if not response.ok:

                    st.error("Cloudflare a rencontré une erreur :")
                    st.code(response.text)

                else:

                    resultat = response.json()

                    if (
                        resultat.get("success")
                        and isinstance(resultat.get("result"), dict)
                        and resultat["result"].get("image")
                    ):

                        image_base64 = resultat["result"]["image"]
                        image_bytes = base64.b64decode(image_base64)

                        st.session_state.galerie_images.append({
                            "image": image_bytes,
                            "description": description.strip(),
                            "style": style,
                            "date": datetime.datetime.now().strftime("%d/%m/%Y à %H:%M")
                        })

                        st.success("Ton image est prête et enregistrée dans ta galerie ! 🎉")

                        st.image(
                            image_bytes,
                            caption=f"Image créée avec le style {style}",
                            use_container_width=True
                        )

                        st.download_button(
                            label="📥 Télécharger mon image",
                            data=image_bytes,
                            file_name="mon_image_IA.png",
                            mime="image/png",
                            use_container_width=True
                        )

                    else:

                        st.error("La génération n'a pas abouti.")
                        st.code(str(resultat.get("errors", resultat)))

            except KeyError as e:

                st.error(f"Secret Cloudflare introuvable : {e}")

            except Exception as e:

                st.error("Une erreur est survenue :")
                st.code(f"{type(e).__name__}: {e}")


# ==========================================
# ONGLET 3 : CALCULATRICE
# ==========================================

if st.session_state.page == "Calculatrice":
    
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

# ==========================================
# ONGLET 4 : GALERIE PERSONNELLE
# ==========================================

if st.session_state.page == "Galerie":

    st.header("🖼️ Mon espace personnel")

    onglet_images, onglet_conversations = st.tabs([
        "🖼️ Mes images",
        "💬 Mes conversations"
    ])

    # ======================================
    # PARTIE 1 : IMAGES
    # ======================================

    with onglet_images:

        st.subheader("🎨 Mes créations IA")

        if not st.session_state.galerie_images:

            st.info(
                "Aucune image pour le moment. "
                "Génère ta première image ! 🎨"
            )

        else:

            st.write(
                f"{len(st.session_state.galerie_images)} image(s)"
            )

            for numero, element in enumerate(
                reversed(st.session_state.galerie_images),
                start=1
            ):

                with st.container(border=True):

                    st.image(
                        element["image"],
                        use_container_width=True
                    )

                    st.write(
                        "**Description :**",
                        element["description"]
                    )

                    st.write("**Style :**", element["style"])

                    st.caption("Créée le " + element["date"])

                    st.download_button(
                        "📥 Télécharger",
                        data=element["image"],
                        file_name=f"image_{numero}.png",
                        mime="image/png",
                        key=f"galerie_download_{numero}"
                    )

    # ======================================
    # PARTIE 2 : CONVERSATIONS
    # ======================================

    with onglet_conversations:

        st.subheader("💬 Mon historique avec l'IA")

        if st.session_state.utilisateur is None:

            st.info(
                "Connecte-toi à ton compte pour retrouver "
                "tes conversations sauvegardées."
            )

            # Historique de la session actuelle
            for discussion in reversed(
                st.session_state.historique
            ):

                with st.container(border=True):

                    st.markdown("**🙋 Toi :**")
                    st.write(discussion["question"])

                    st.markdown("**🤖 Saint-Avertin GPT :**")
                    st.markdown(discussion["reponse"])

        else:

            try:

                conversations = charger_conversations()

                if not conversations:

                    st.info(
                        "Tu n'as pas encore de conversations enregistrées."
                    )

                else:

                    st.success(
                        f"{len(conversations)} conversation(s) retrouvée(s)."
                    )

                    for discussion in conversations:

                        with st.container(border=True):

                            st.caption(
                                "📅 " + str(discussion["created_at"])
                            )

                            st.markdown("**🙋 Toi :**")
                            st.write(discussion["question"])

                            st.markdown("**🤖 Saint-Avertin GPT :**")
                            st.markdown(discussion["reponse"])

            except Exception as erreur:

                st.error(
                    "Impossible de charger ton historique."
                )
                st.code(str(erreur))

                )
# ==========================================
# ONGLET 5 : MON COMPTE
# ==========================================

if st.session_state.page == "Compte":

    st.header("👤 Mon compte")

    if "utilisateur" not in st.session_state:
        st.session_state.utilisateur = None

    if st.session_state.utilisateur:

        st.success(
            f"Connecté avec : {st.session_state.utilisateur.email}"
        )

        if st.button("🚪 Se déconnecter"):

            supabase.auth.sign_out()
            st.session_state.utilisateur = None
            st.rerun()

    else:

        choix = st.radio(
            "Que souhaites-tu faire ?",
            ["Créer un compte", "Se connecter"]
        )

        if choix == "Créer un compte":

            with st.form("formulaire_inscription"):

                email = st.text_input("📧 Adresse e-mail")

                mot_de_passe = st.text_input(
                    "🔒 Mot de passe",
                    type="password"
                )

                confirmation = st.text_input(
                    "🔒 Confirme ton mot de passe",
                    type="password"
                )

                inscription = st.form_submit_button(
                    "Créer mon compte"
                )

            if inscription:

                if not email.strip() or not mot_de_passe:
                    st.warning("Remplis tous les champs.")

                elif len(mot_de_passe) < 8:
                    st.warning("Le mot de passe doit contenir au moins 8 caractères.")

                elif mot_de_passe != confirmation:
                    st.error("Les deux mots de passe sont différents.")

                else:
                    try:
                        reponse = supabase.auth.sign_up({
                            "email": email.strip(),
                            "password": mot_de_passe
                        })

                        if reponse.session:
                            st.session_state.utilisateur = reponse.user
                            st.success("Compte créé avec succès ! 🎉")
                            st.rerun()

                        else:
                            st.success(
                                "Compte créé ! Vérifie tes e-mails "
                                "pour confirmer ton inscription."
                            )

                    except Exception as e:
                        st.error("Impossible de créer le compte.")
                        st.code(str(e))

        else:

            with st.form("formulaire_connexion"):

                email = st.text_input("📧 Adresse e-mail")

                mot_de_passe = st.text_input(
                    "🔒 Mot de passe",
                    type="password"
                )

                connexion = st.form_submit_button(
                    "Se connecter"
                )

            if connexion:

                try:
                    reponse = supabase.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": mot_de_passe
                    })

                    st.session_state.utilisateur = reponse.user

                    st.success("Connexion réussie ! 🎉")
                    st.rerun()

                except Exception:
                    st.error(
                        "Adresse e-mail ou mot de passe incorrect."
                    )
