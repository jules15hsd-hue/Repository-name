import difflib
import json
import os
import datetime
from sklearn import tree

# --- 1. PRÉPARATION DE L'IA DES FRUITS (MACHINE LEARNING) ---
caracteristiques = (
    (140, 0),
    (130, 0),
    (150, 1),
    (170, 1),
    (120, 0),
    (180, 1)
)
etiquettes = (0, 0, 1, 1, 0, 1)

ia_fruits = tree.DecisionTreeClassifier()
ia_fruits = ia_fruits.fit(caracteristiques, etiquettes)

# --- 2. CERVEAU INITIAL ENRICHI + MÉMOIRE PERMANENTE ---
fichier_memoire = "memoire_ia_v3.json"

cerveau_base = {
    # Salutations & Identité
    "bonjour": "Bonjour ! Je suis ton IA 3.0. Pose-moi une question, ou tape 'fruit', 'calcul' ou 'heure'.",
    "salut": "Salut ! Prêt à discuter ou à apprendre de nouvelles choses ?",
    "coucou": "Coucou ! Comment vas-tu aujourd'hui ?",
    "ca va": "Je fonctionne à 100 % de mes capacités ! Et toi ?",
    "comment tu t'appelles": "Je suis ton assistant IA personnel codé en Python sur IDLE.",
    "qui t'a créé": "C'est toi ! Tu m'as programmé et fait évoluer étape par étape.",
    "quel age as tu": "Je viens tout juste d'être codé, mais ma mémoire grandit chaque jour !",
    "merci": "Avec grand plaisir ! As-tu une autre question ?",
    "au revoir": "À bientôt ! N'oublie pas de taper 'quitter' pour fermer proprement.",
    
    # Sciences & Culture Générale
    "quelle est la capitale de la france": "La capitale de la France est Paris.",
    "quelle est la vitesse de la lumiere": "La lumière voyage à environ 300 000 kilomètres par seconde dans le vide.",
    "combien y a t il de planetes dans le systeme solaire": "Il y a 8 planètes : Mercure, Vénus, la Terre, Mars, Jupiter, Saturne, Uranus et Neptune.",
    "pourquoi le ciel est bleu": "C'est dû à la diffusion de la lumière du soleil par l'atmosphère terrestre (diffusion de Rayleigh).",
    "qui a invente l'ampoule": "Thomas Edison a popularisé et commercialisé l'ampoule électrique en 1879.",
    "quelle est la plus haute montagne du monde": "C'est l'Everest, qui culmine à 8 849 mètres d'altitude.",
    
    # Informatique & IA
    "c'est quoi python": "Python est un langage de programmation puissant, simple à lire et numéro 1 pour créer des IA !",
    "c'est quoi une intelligence artificielle": "C'est un programme informatique capable d'apprendre, de raisonner ou de résoudre des problèmes.",
    "c'est quoi le machine learning": "C'est l'apprentissage automatique : l'IA apprend à partir d'exemples au lieu de suivre des règles fixes.",
    "c'est quoi un algorithme": "C'est une suite d'instructions précises étape par étape pour résoudre un problème.",
    
    # Humour & Détente
    "raconte une blague": "Que dit un informaticien quand il s'ennuie ? Je m'ennuie... C'est un peu binaire comme blague, non ?",
    "une autre blague": "Pourquoi les plongeurs plongent-ils toujours en arrière ? Parce que sinon ils tombent dans le bateau !",
    "donne moi un conseil": "Apprends un peu de code chaque jour, c'est comme ça qu'on crée de grands projets !"
}

# Fusionner le cerveau de base avec ce que vous lui avez déjà appris sur votre PC
if os.path.exists(fichier_memoire):
    with open(fichier_memoire, "r", encoding="utf-8") as f:
        memoire_sauvegardee = json.load(f)
    cerveau = {**cerveau_base, **memoire_sauvegardee}
else:
    cerveau = cerveau_base

print("==================================================")
print("   ASSISTANT IA 3.0 PRÊT (CERVEAU ENRICHI)        ")
print("==================================================")
print("Je connais déjà", len(cerveau), "sujets ! Commandes : 'fruit', 'calcul', 'heure', 'quitter'.")

# --- 3. BOUCLE D'INTELLIGENCE ET D'APPRENTISSAGE ---
while True:
    question = input("\nVous : ").lower().strip()
    
    if question == "":
        continue
        
    elif question == "quitter":
        print("IA : Au revoir ! Toutes mes connaissances sont sauvegardées.")
        break
        
    # Pouvoir 1 : L'heure et la date en direct
    elif "heure" in question or "date" in question:
        maintenant = datetime.datetime.now()
        print("IA : Nous sommes le", maintenant.strftime("%d/%m/%Y"), "et il est", maintenant.strftime("%H:%M"))

    # Pouvoir 2 : L'IA des fruits (Machine Learning)
    elif "fruit" in question:
        print("IA : D'accord, analysons ton fruit !")
        try:
            poids = int(input("   -> Poids en grammes (ex: 160) : "))
            texture = int(input("   -> Texture (0 = lisse, 1 = rugueuse) : "))
            resultat = ia_fruits.predict(((poids, texture),))
            if resultat == (0,):
                print("IA : D'après mon modèle, c'est une Pomme !")
            else:
                print("IA : D'après mon modèle, c'est une Orange !")
        except ValueError:
            print("IA : Il faut entrer uniquement des nombres !")

    # Pouvoir 3 : Calculatrice
    elif "calcul" in question:
        operation = input("   -> Écris ton calcul (ex: 125 * 8) : ")
        try:
            print("IA : Le résultat est", eval(operation))
        except Exception:
            print("IA : Je n'ai pas compris ce calcul.")
            
    # Pouvoir 4 : Discussion intelligente + Apprentissage permanent
    else:
        # Cherche la phrase la plus proche même s'il y a des fautes d'orthographe (seuil à 55%)
        correspondances = difflib.get_close_matches(question, cerveau.keys(), n=1, cutoff=0.55)
        
        if correspondances:
            meilleure_question = next(iter(correspondances))
            print("IA :", cerveau[meilleure_question])
        else:
            print("IA : Je ne connais pas encore ce sujet.")
            nouvelle_reponse = input("Apprends-moi ! Que dois-je répondre à cette question ? : ")
            
            if nouvelle_reponse.strip() != "":
                cerveau[question] = nouvelle_reponse
                with open(fichier_memoire, "w", encoding="utf-8") as f:
                    json.dump(cerveau, f, ensure_ascii=False, indent=4)
                print("IA : Merci ! J'ai mémorisé cette info (Total :", len(cerveau), "connaissances).")
            else:
                print("IA : D'accord, je n'enregistre rien.")

from sklearn import tree

# 1. Entraînement de l'IA : (poids en grammes, texture : 0 = lisse, 1 = rugueuse)
caracteristiques = (
    (140, 0),
    (130, 0),
    (150, 1),
    (170, 1)
)
etiquettes = (0, 0, 1, 1)

ia = tree.DecisionTreeClassifier()
ia = ia.fit(caracteristiques, etiquettes)

# 2. Interaction avec vous
print("--- TESTEZ VOTRE IA ---")
poids = int(input("Entrez le poids du fruit en grammes (ex: 165) : "))
texture = int(input("Texture ? Tapez 0 pour lisse, 1 pour rugueuse : "))

# 3. Prédiction selon vos réponses
resultat = ia.predict(((poids, texture),))

if resultat == (0,):
    print("-> L'IA pense que c'est une Pomme !")
else:
    print("-> L'IA pense que c'est une Orange !")



import difflib
from sklearn import tree

# --- 1. PRÉPARATION DE L'IA DES FRUITS ---
caracteristiques = (
    (140, 0),
    (130, 0),
    (150, 1),
    (170, 1)
)
etiquettes = (0, 0, 1, 1)

ia_fruits = tree.DecisionTreeClassifier()
ia_fruits = ia_fruits.fit(caracteristiques, etiquettes)

# --- 2. MÉMOIRE DU CHATBOT ---
cerveau = {
    "bonjour": "Salut ! Comment puis-je t'aider ? (Astuce : tape 'fruit' pour tester mon IA)",
    "comment tu t'appelles": "Je suis ton assistant IA hybride codé sur IDLE !",
    "qui t'a créé": "C'est toi qui m'as programmé en Python !",
    "merci": "Avec plaisir ! As-tu une autre question ?"
}

print("=== ASSISTANT IA HYBRIDE PRÊT ===")
print("Discute avec moi, tape 'fruit' pour deviner un fruit, ou 'quitter' pour arrêter.")

# --- 3. BOUCLE DE DISCUSSION ---
while True:
    question = input("\nVous : ").lower()
    
    if question == "quitter":
        print("IA : Au revoir !")
        break
        
    # Déclenchement de l'IA des fruits si le mot "fruit" est dans la phrase
    elif "fruit" in question:
        print("IA : D'accord, analysons ton fruit !")
        poids = int(input("   -> Quel est son poids en grammes (ex: 160) ? : "))
        texture = int(input("   -> Sa texture ? (0 = lisse, 1 = rugueuse) : "))
        
        resultat = ia_fruits.predict(((poids, texture),))
        
        if resultat == (0,):
            print("IA : D'après mes calculs, c'est une Pomme !")
        else:
            print("IA : D'après mes calculs, c'est une Orange !")
            
    # Sinon, le chatbot répond normalement ou apprend
    else:
        correspondances = difflib.get_close_matches(question, cerveau.keys(), n=1, cutoff=0.5)
        
        if correspondances:
            meilleure_question = next(iter(correspondances))
            print("IA :", cerveau[meilleure_question])
        else:
            print("IA : Je ne connais pas encore la réponse à ça.")
            nouvelle_reponse = input("Quelle réponse dois-je apprendre pour cette phrase ? : ")
            cerveau[question] = nouvelle_reponse
            print("IA : C'est noté, j'ai enregistré cette réponse !")
            import difflib
import json
import os
from sklearn import tree

# --- 1. PRÉPARATION DE L'IA DES FRUITS ---
caracteristiques = (
    (140, 0),
    (130, 0),
    (150, 1),
    (170, 1)
)
etiquettes = (0, 0, 1, 1)

ia_fruits = tree.DecisionTreeClassifier()
ia_fruits = ia_fruits.fit(caracteristiques, etiquettes)

# --- 2. CHARGEMENT DE LA MÉMOIRE PERMANENTE ---
fichier_memoire = "memoire_ia.json"

if os.path.exists(fichier_memoire):
    with open(fichier_memoire, "r", encoding="utf-8") as f:
        cerveau = json.load(f)
else:
    cerveau = {
        "bonjour": "Salut ! Tape 'fruit' pour analyser un fruit, ou 'calcul' pour faire des maths.",
        "comment tu t'appelles": "Je suis ton IA 2.0 avec mémoire permanente !",
        "qui t'a créé": "C'est toi qui m'as programmé sur Python IDLE !",
        "merci": "Avec plaisir ! As-tu une autre question ?"
    }

print("=== ASSISTANT IA 2.0 PRÊT (MÉMOIRE ACTIVÉE) ===")
print("Commandes spéciales : 'fruit', 'calcul', ou 'quitter'.")

# --- 3. BOUCLE DE DISCUSSION ---
while True:
    question = input("\nVous : ").lower()
    
    if question == "quitter":
        print("IA : Au revoir ! Ma mémoire est bien sauvegardée.")
        break
        
    # Pouvoir 1 : L'IA des fruits
    elif "fruit" in question:
        print("IA : Analysons ton fruit !")
        poids = int(input("   -> Poids en grammes (ex: 160) : "))
        texture = int(input("   -> Texture (0 = lisse, 1 = rugueuse) : "))
        
        resultat = ia_fruits.predict(((poids, texture),))
        if resultat == (0,):
            print("IA : C'est une Pomme !")
        else:
            print("IA : C'est une Orange !")

    # Pouvoir 2 : Calculatrice
    elif "calcul" in question:
        operation = input("   -> Écris ton calcul (ex: 25 * 4 + 10) : ")
        try:
            print("IA : Le résultat est", eval(operation))
        except Exception:
            print("IA : Je n'ai pas compris ce calcul.")
            
    # Pouvoir 3 : Discussion + Apprentissage permanent
    else:
        correspondances = difflib.get_close_matches(question, cerveau.keys(), n=1, cutoff=0.5)
        
        if correspondances:
            meilleure_question = next(iter(correspondances))
            print("IA :", cerveau[meilleure_question])
        else:
            print("IA : Je ne connais pas encore la réponse.")
            nouvelle_reponse = input("Quelle réponse dois-je apprendre pour toujours ? : ")
            cerveau[question] = nouvelle_reponse
            
            # Sauvegarde automatique dans le fichier sur votre PC
            with open(fichier_memoire, "w", encoding="utf-8") as f:
                json.dump(cerveau, f, ensure_ascii=False, indent=4)
                
            print("IA : C'est enregistré dans mon disque dur ! Je m'en souviendrai même après redémarrage.")

import streamlit as st
import difflib
import datetime
from sklearn import tree

st.set_page_config(page_title="Mon IA Python", page_icon="🤖")
st.title("🤖 Mon Assistant IA en ligne")

# --- 1. PRÉPARATION DE L'IA DES FRUITS ---
caracteristiques = (
    (140, 0),
    (130, 0),
    (150, 1),
    (170, 1)
)
etiquettes = (0, 0, 1, 1)
ia_fruits = tree.DecisionTreeClassifier().fit(caracteristiques, etiquettes)

# --- 2. MÉMOIRE DU CHATBOT ---
if "cerveau" not in st.session_state:
    st.session_state.cerveau = {
        "bonjour": "Bonjour ! Je suis une IA codée en Python et accessible sur le web !",
        "comment tu t'appelles": "Je suis l'assistant IA créé par mon développeur.",
        "qui t'a créé": "C'est mon créateur qui m'a codé sur IDLE et mis en ligne !",
        "merci": "Avec plaisir ! Pose-moi une autre question."
    }

# --- 3. ONGLET 1 : CHATBOT & ONGLET 2 : IA DES FRUITS ---
onglet1, onglet2 = st.tabs(("💬 Discuter avec l'IA", "🍎 Analyser un fruit"))

with onglet1:
    question = st.text_input("Pose ta question à l'IA :").lower().strip()
    
    if question:
        if "heure" in question:
            maintenant = datetime.datetime.now()
            st.success(f"Il est {maintenant.strftime('%H:%M')}.")
        else:
            correspondances = difflib.get_close_matches(question, st.session_state.cerveau.keys(), n=1, cutoff=0.55)
            if correspondances:
                meilleure = next(iter(correspondances))
                st.info(f"**IA :** {st.session_state.cerveau[meilleure]}")
            else:
                st.warning("Je ne connais pas encore cette question. Apprends-moi !")
                nouvelle_rep = st.text_input("Quelle réponse dois-je retenir ?")
                if st.button("Enregistrer la réponse") and nouvelle_rep:
                    st.session_state.cerveau[question] = nouvelle_rep
                    st.success("C'est appris ! Repose ta question pour tester.")

with onglet2:
    st.write("L'IA devine si c'est une **Pomme** ou une **Orange** :")
    poids = st.slider("Poids du fruit (en grammes)", 100, 250, 150)
    texture_texte = st.radio("Texture de la peau :", ("Lisse", "Rugueuse"))
    texture = 0 if texture_texte == "Lisse" else 1
    
    if st.button("Analyser le fruit"):
        resultat = ia_fruits.predict(((poids, texture),))
        if resultat == (0,):
            st.success("🍎 L'IA pense que c'est une **Pomme** !")
        else:
            st.success("🍊 L'IA pense que c'est une **Orange** !")



