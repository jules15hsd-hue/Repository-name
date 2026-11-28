import streamlit as st
import difflib
import datetime
import requests
from sklearn import tree

st.set_page_config(page_title="Mon IA Encyclopédique", page_icon="🧠")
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
        "bonjour": "Bonjour ! Pose-moi n'importe quelle question ou demande-moi la définition d'un mot !",
        "salut": "Salut ! Je connais maintenant tout le dictionnaire et Wikipédia par cœur !",
        "coucou": "Coucou ! Quel mot ou sujet veux-tu explorer aujourd'hui ?",
        "ca va": "Je tourne à plein régime ! Et toi ?",
        "comment tu t'appelles": "Je suis l'IA encyclopédique créée par Jules.",
        "qui t'a créé": "C'est Jules qui m'a programmé en Python et connecté au savoir mondial !",
        "merci": "Avec grand plaisir ! As-tu un autre mot à chercher ?",
        "au revoir": "À bientôt !",
        "raconte une blague": "Que dit un informaticien quand il s'ennuie ? Je m'ennuie... C'est binaire, non ?"
    }

# --- FONCTION DE RECHERCHE DICTIONNAIRE & ENCYCLOPÉDIE ---
def chercher_savoir(texte):
    mots_inutiles = ("c'est quoi ", "qu'est-ce que ", "qu'est ce que ", "definition de ", "définition de ", "def de ", "qui est ", "le ", "la ", "les ", "un ", "une ", "des ", "l'", "d'", "?")
    mot_cle = texte
    for mot in mots_inutiles:
        mot_cle = mot_cle.replace(mot, "")
    mot_cle = mot_cle.strip()
    
    if not mot_cle:
        return None

    headers = {"User-Agent": "MonIAPythonJules/1.0 (contact@exemple.fr)"}
    
    try:
        # 1. Trouver le titre exact de l'article sur Wikipédia FR
        url_recherche = "https://wikipedia.org"
        params_recherche = {
            "action": "opensearch",
            "search": mot_cle,
            "limit": 1,
            "namespace": 0,
            "format": "json"
        }
        r_search = requests.get(url_recherche, params=params_recherche, headers=headers, timeout=5).json()
        
        # Récupérer le premier résultat trouvé
        titres = r_search[1]
        if not titres:
            return None
            
        titre_exact = next(iter(titres))
        
        # 2. Récupérer le résumé officiel de cet article
        url_resume = f"https://wikipedia.org{titre_exact}"
        r_resume = requests.get(url_resume, headers=headers, timeout=5).json()
        
        if "extract" in r_resume and r_resume["extract"]:
            return f"📖 **{titre_exact} :**\n\n{r_resume['extract']}"
        return None
    except Exception:
        return None

# --- 3. ONGLETS DU SITE WEB ---
onglet1, onglet2, onglet3 = st.tabs(("💬 IA & Dictionnaire", "🍎 Analyser un fruit", "🧮 Calculatrice"))

with onglet1:
    st.caption("💡 Tape un mot (ex: *Photosynthèse*, *Napoléon*, *Trou noir*) ou pose une question !")
    question = st.text_input("Que veux-tu savoir ? :").lower().strip()
    
    if question:
        if "heure" in question or "date" in question:
            maintenant = datetime.datetime.now()
            st.success(f"Nous sommes le {maintenant.strftime('%d/%m/%Y')} et il est {maintenant.strftime('%H:%M')}.")
        else:
            correspondances = difflib.get_close_matches(question, st.session_state.cerveau.keys(), n=1, cutoff=0.75)
            if correspondances:
                meilleure = next(iter(correspondances))
                st.info(f"**IA :** {st.session_state.cerveau[meilleure]}")
            else:
                with st.spinner("Recherche dans ma mémoire..."):
                    definition = chercher_savoir(question)
                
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

