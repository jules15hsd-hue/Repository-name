import streamlit as st
import difflib
import datetime
from sklearn import tree

st.set_page_config(page_title="Mon IA Python", page_icon="🤖")
st.title("🤖 Mon Assistant IA 3.0 en ligne")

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

# --- 2. MÉMOIRE DU CHATBOT (22 SUJETS) ---
if "cerveau" not in st.session_state:
    st.session_state.cerveau = {
        "bonjour": "Bonjour ! Je suis ton IA 3.0 en ligne. Pose-moi une question ou utilise les onglets ci-dessus !",
        "salut": "Salut ! Prêt à discuter ou à apprendre de nouvelles choses ?",
        "coucou": "Coucou ! Comment vas-tu aujourd'hui ?",
        "ca va": "Je fonctionne à 100 % de mes capacités ! Et toi ?",
        "comment tu t'appelles": "Je suis ton assistant IA personnel créé par Jules.",
        "qui t'a créé": "C'est Jules qui m'a programmé en Python et mis en ligne !",
        "quel age as tu": "Je viens tout juste d'être codé, mais ma mémoire grandit chaque jour !",
        "merci": "Avec grand plaisir ! As-tu une autre question ?",
        "au revoir": "À bientôt !",
        "quelle est la capitale de la france": "La capitale de la France est Paris.",
        "quelle est la vitesse de la lumiere": "La lumière voyage à environ 300 000 kilomètres par seconde dans le vide.",
        "combien y a t il de planetes dans le systeme solaire": "Il y a 8 planètes : Mercure, Vénus, la Terre, Mars, Jupiter, Saturne, Uranus et Neptune.",
        "pourquoi le ciel est bleu": "C'est dû à la diffusion de la lumière du soleil par l'atmosphère terrestre.",
        "qui a invente l'ampoule": "Thomas Edison a popularisé l'ampoule électrique en 1879.",
        "quelle est la plus haute montagne du monde": "C'est l'Everest, qui culmine à 8 849 mètres d'altitude.",
        "c'est quoi python": "Python est un langage de programmation puissant et numéro 1 pour créer des IA !",
        "c'est quoi une intelligence artificielle": "C'est un programme informatique capable d'apprendre, de raisonner ou de résoudre des problèmes.",
        "c'est quoi le machine learning": "C'est l'apprentissage automatique : l'IA apprend à partir d'exemples.",
        "c'est quoi un algorithme": "C'est une suite d'instructions précises étape par étape pour résoudre un problème.",
        "raconte une blague": "Que dit un informaticien quand il s'ennuie ? Je m'ennuie... C'est un peu binaire comme blague, non ?",
        "une autre blague": "Pourquoi les plongeurs plongent-ils toujours en arrière ? Parce que sinon ils tombent dans le bateau !",
        "donne moi un conseil": "Apprends un peu de code chaque jour, c'est comme ça qu'on crée de grands projets !"
    }

# --- 3. ONGLETS DU SITE WEB ---
onglet1, onglet2, onglet3 = st.tabs(("💬 Discuter avec l'IA", "🍎 Analyser un fruit", "🧮 Calculatrice"))

with onglet1:
    st.caption(f"🧠 Connaissances en mémoire : {len(st.session_state.cerveau)} sujets")
    question = st.text_input("Pose ta question à l'IA (ex: bonjour, quelle heure est-il, raconte une blague...) :").lower().strip()
    
    if question:
        if "heure" in question or "date" in question:
            maintenant = datetime.datetime.now()
            st.success(f"Nous sommes le {maintenant.strftime('%d/%m/%Y')} et il est {maintenant.strftime('%H:%M')}.")
        else:
            correspondances = difflib.get_close_matches(question, st.session_state.cerveau.keys(), n=1, cutoff=0.55)
            if correspondances:
                meilleure = next(iter(correspondances))
                st.info(f"**IA :** {st.session_state.cerveau[meilleure]}")
            else:
                st.warning("Je ne connais pas encore cette question. Apprends-moi !")
                nouvelle_rep = st.text_input("Quelle réponse dois-je retenir pour cette question ?")
                if st.button("Enregistrer la réponse") and nouvelle_rep:
                    st.session_state.cerveau[question] = nouvelle_rep
                    st.success("C'est appris ! Efface ta question et repose-la pour tester.")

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



