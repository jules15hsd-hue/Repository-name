import streamlit as st
import difflib
import datetime
import requests
from sklearn import tree

st.set_page_config(page_title="Mon IA Dictionnaire", page_icon="🧠")
st.title("🧠 Mon Assistant IA & Dictionnaire")

# --- 1. PRÉPARATION DE L'IA DES FRUITS ---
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

# --- 2. MÉMOIRE RAPIDE DE L'IA ---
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

# --- 3. FONCTION DICTIONNAIRE FRANÇAIS + ENCYCLOPÉDIE ---
def chercher_dans_dictionnaire(texte):
    mots_inutiles = (
        "c'est quoi ", "qu'est-ce que ", "qu'est ce que ",
        "definition de ", "définition de ", "def de ",
        "definition ", "définition ", "qui est ",
        "que veut dire ", "signification de ",
        "le ", "la ", "les ", "un ", "une ", "des ", "l'", "d'", "?"
    )
    mot_cle = texte
    for mot in mots_inutiles:
        mot_cle = mot_cle.replace(mot, "")
    mot_cle = mot_cle.strip()
    
    if not mot_cle:
        return None

    headers = {"User-Agent": "MonIADictionnaireJules/3.0 (https://streamlit.io)"}
    
    # A. Recherche sur Wikipédia FR (API directe très fiable)
    try:
        url_wiki = "https://wikipedia.org"
        params_wiki = {
            "action": "query",
            "list": "search",
            "srsearch": mot_cle,
            "srlimit": 1,
            "format": "json"
        }
        r_search = requests.get(url_wiki, params=params_wiki, headers=headers, timeout=5).json()
        resultats = r_search.get("query", {}).get("search", ())
        
        if resultats:
            premier_resultat = next(iter(resultats))
            titre_exact = premier_resultat.get("title")
            
            url_resume = f"https://wikipedia.org{titre_exact}"
            r_resume = requests.get(url_resume, headers=headers, timeout=5).json()
            extrait = r_resume.get("extract")
            if extrait:
                return f"📖 **Dictionnaire & Encyclopédie ({titre_exact}) :**\n\n{extrait}"
    except Exception as e:
        return f"⚠️ Erreur technique : {e}"

    return None

# --- 4. ONGLETS DU SITE WEB ---
onglet1, onglet2, onglet3 = st.tabs(("💬 IA & Dictionnaire", "🍎 Analyser un fruit", "🧮 Calculatrice"))

with onglet1:
    st.caption(f"🧠 Connaissances en cache : {len(st.session_state.cerveau)} | Accès au dictionnaire mondial activé")
    question = st.text_input("Écris un mot ou une question (ex: photosynthèse, éphémère, Napoléon) :").lower().strip()
    
    if question:
        if "heure" in question or "date" in question:
            maintenant = datetime.datetime.now()
            st.success(f"Nous sommes le {maintenant.strftime('%d/%m/%Y')} et il est {maintenant.strftime('%H:%M')}.")
        else:
            correspondances = difflib.get_close_matches(question, st.session_state.cerveau.keys(), n=1, cutoff=0.8)
            if correspondances:
                meilleure = next(iter(correspondances))
                st.info(f"**IA :** {st.session_state.cerveau.get(meilleure)}")
            else:
                with st.spinner("Recherche dans le dictionnaire..."):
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
