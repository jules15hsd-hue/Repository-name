import streamlit as st
import difflib
import datetime
import requests
from sklearn import tree

st.set_page_config(page_title="Mon IA Dictionnaire", page_icon="🧠")
st.title("🧠 Mon Assistant IA & Dictionnaire")

# --- 1. CHARGEMENT DU DICTIONNAIRE COMPLET EN MÉMOIRE (100% AUTONOME) ---
@st.cache_data
def charger_dictionnaire_complet():
    # Télécharge une base de données ouverte de définitions françaises hébergée sur GitHub (jamais bloquée)
    url = "https://githubusercontent.com"
    # Base francophone directe (Dictionnaire français JSON)
    url_fr = "https://githubusercontent.com"
    try:
        r = requests.get(url_fr, timeout=15)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {}

with st.spinner("Chargement du dictionnaire français dans le cerveau de l'IA..."):
    dico_complet = charger_dictionnaire_complet()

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

    # Recherche directe dans le dictionnaire chargé en mémoire
    if dico_complet and mot_cle in dico_complet:
        donnees = dico_complet.get(mot_cle)
        if isinstance(donnees, dict):
            # Extraire la définition selon la structure du dictionnaire
            defs = donnees.get("definitions") or donnees.get("definition") or str(donnees)
            if isinstance(defs, (list, tuple)):
                texte_def = "\n- ".join(str(d) for d in defs)
                return f"📕 **Dictionnaire ({mot_cle}) :**\n\n- {texte_def}"
            return f"📕 **Dictionnaire ({mot_cle}) :**\n\n{defs}"
        elif isinstance(donnees, (list, tuple)):
            texte_def = "\n- ".join(str(d) for d in donnees)
            return f"📕 **Dictionnaire ({mot_cle}) :**\n\n- {texte_def}"
        else:
            return f"📕 **Dictionnaire ({mot_cle}) :**\n\n{donnees}"

    # Recherche approchée si le mot a une petite faute d'orthographe
    if dico_complet:
        proches = difflib.get_close_matches(mot_cle, dico_complet.keys(), n=1, cutoff=0.85)
        if proches:
            mot_trouve = next(iter(proches))
            donnees = dico_complet.get(mot_trouve)
            return f"📕 **Dictionnaire (vous vouliez dire *{mot_trouve}*) :**\n\n{donnees}"

    return None

# --- 5. ONGLETS DU SITE WEB ---
onglet1, onglet2, onglet3 = st.tabs(("💬 IA & Dictionnaire", "🍎 Analyser un fruit", "🧮 Calculatrice"))

with onglet1:
    nb_mots = len(dico_complet) if dico_complet else 0
    st.caption(f"🧠 Dictionnaire chargé : **{nb_mots} mots** en mémoire + {len(st.session_state.cerveau)} phrases apprises")
    question = st.text_input("Écris un mot du dictionnaire (ex: photosynthèse, éphémère, algorithme) :").lower().strip()
    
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
