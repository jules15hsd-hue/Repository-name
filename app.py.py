import streamlit as st
import difflib
import datetime
from sklearn import tree
from wiktionaryparser import WiktionaryParser

st.set_page_config(page_title="Mon IA Dictionnaire", page_icon="🧠")
st.title("🧠 Mon Assistant IA & Dictionnaire")

# --- 1. INITIALISATION DU DICTIONNAIRE OFFICIEL (FRANÇAIS) ---
@st.cache_resource
def charger_parseur():
    parser = WiktionaryParser()
    parser.set_default_language("french")
    return parser

parser = charger_parseur()

# --- 2. PRÉPARATION DE L'IA DES FRUITS ---
caracteristiques = (
    (140, 0),
    (130, 0),
    (150, 1),
    (170, 1),
    (120, 0),
    (180, 1)
)
etiquettes = (0, 0, 1, 1, 0, 1)
ia_fruits = tree.DecisionTreeClassifier().fit(caracteristiques, etiquettes)

# --- 3. MÉMOIRE RAPIDE DE L'IA ---
if "cerveau" not in st.session_state:
    st.session_state.cerveau = {
        "bonjour": "Bonjour ! Je connais le dictionnaire français par cœur. Demande-moi n'importe quel mot !",
        "salut": "Salut ! Quel mot veux-tu que je définisse ?",
        "coucou": "Coucou ! Pose-moi une question ou tape un mot du dictionnaire.",
        "ca va": "Je fonctionne à 100 % ! Et toi ?",
        "comment tu t'appelles": "Je suis l'IA dictionnaire créée par Jules.",
        "qui t'a créé": "C'est Jules qui m'a programmé en Python et connecté au dictionnaire !",
        "merci": "Avec plaisir ! As-tu un autre mot à chercher ?",
        "au revoir": "À bientôt !",
        "raconte une blague": "Que dit un informaticien quand il s'ennuie ? Je m'ennuie... C'est binaire, non ?"
    }

# --- 4. FONCTION DE RECHERCHE DANS LE DICTIONNAIRE ---
def chercher_dans_dictionnaire(texte):
    mots_inutiles = (
        "c'est quoi ", "qu'est-ce que ", "qu'est ce que ",
        "definition de ", "définition de ", "def de ",
        "definition ", "définition ", "que veut dire ",
        "signification de ", "le ", "la ", "les ", "un ", "une ", "des ", "l'", "d'", "?"
    )
    mot_cle = texte
    for mot in mots_inutiles:
        mot_cle = mot_cle.replace(mot, "")
    mot_cle = mot_cle.strip().lower()
    
    if not mot_cle:
        return None

    try:
        resultat = parser.fetch(mot_cle, "french")
        if resultat:
            premier_bloc = next(iter(resultat))
            definitions = premier_bloc.get("definitions", ())
            if definitions:
                prem_def = next(iter(definitions))
                liste_textes = prem_def.get("text", ())
                if liste_textes:
                    texte_final = "\n- ".join(liste_textes)
                    return f"📕 **Dictionnaire ({mot_cle}) :**\n\n- {texte_final}"
    except Exception:
        pass

    return None

# --- 5. ONGLETS DU SITE WEB ---
onglet1, onglet2, onglet3 = st.tabs(("💬 IA & Dictionnaire", "🍎 Analyser un fruit", "🧮 Calculatrice"))

with onglet1:
    st.caption(f"🧠 Dictionnaire français connecté | {len(st.session_state.cerveau)} phrases en mémoire rapide")
    question = st.text_input("Écris un mot du dictionnaire (ex: photosynthèse, éphémère, manger) :").lower().strip()
    
    if question:
        if "heure" in question or "date" in question:
            maintenant = datetime.datetime.now()
            st.success(f"Nous sommes le {maintenant.strftime('%d/%m/%Y')} et il est {maintenant.strftime('%H:%M')}.")
        else:
            correspondances = difflib.get_close_matches(question, st.session_state.cerveau.keys(), n=1, cutoff=0.85)
            if correspondances:
                meilleure = next(iter(correspondances))
                st.info(f"**IA :** {st.session_state.cerveau.get(meilleure)}")
            else:
                with st.spinner("Recherche de la définition..."):
                    definition = chercher_dans_dictionnaire(question)
                if definition:
                    st.success(definition)
                    st.session_state.cerveau[question] = definition
                else:
                    st.warning("Je n'ai pas trouvé ce mot. Apprends-moi sa définition !")
                    nouvelle_rep = st.text_input("Quelle définition dois-je retenir ?")
                    if st.button("Enregistrer") and nouvelle_rep:
                        st.session_state.cerveau[question] = nouvelle_rep
                        st.success("C'est enregistré dans ma mémoire !")

with onglet2:
    st.write("L'IA devine si c'est une **Pomme** ou une **Orange** :")
    poids = st.slider("Poids du fruit (en grammes)", 100, 250, 150)
    texture_texte = st.radio("Texture de la peau :", ("Lisse", "Rugueuse"))
    texture = 0 if texture_texte == "Lisse" else 1
    
    if st.button("Analyser le fruit"):
        resultat = ia_fruits.predict(((poids, texture),))
        if resultat == (0,):
            st.success("🍎 D'après mes calculs, c'est une **Pomme** !")
        else:
            st.success("🍊 D'après mes calculs, c'est une **Orange** !")

with onglet3:
    operation = st.text_input("Écris ton calcul (ex: 125 * 8 + 10) :")
    if st.button("Calculer") and operation:
        try:
            st.success(f"Résultat : **{eval(operation)}**")
        except Exception:
            st.error("Je n'ai pas compris ce calcul.")
