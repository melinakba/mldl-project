# Dashboard du projet MLDP
# Lancer depuis la racine du projet : streamlit run dashboard.py
from pathlib import Path
import pandas as pd
import streamlit as st

results_dir = Path("results")   # tableaux et figures créés par les notebooks 02, 03 et 04

st.set_page_config(page_title="Détection d'intrusions", layout="wide")
st.title("Détection d'intrusions réseau")

# Arrêter ici si les notebooks n'ont pas encore été exécutés
if not (results_dir / "comparaison_modeles.csv").exists():
    st.error("Exécuter d'abord les notebooks 01 à 04 : le fichier comparaison_modeles.csv est introuvable.")
    st.stop()

comparaison = pd.read_csv(results_dir / "comparaison_modeles.csv")

# --- Choix de l'utilisateur, dans la barre de gauche ---
classification = st.sidebar.radio("Classification", ["Binaire", "Multiclasse"])
version = st.sidebar.radio("Version des données", ["Sans PCA", "Avec PCA"])
modele = st.sidebar.selectbox("Modèle", ["Logistic Regression", "LightGBM", "MLP"])

# --- 1. Comparaison des trois modèles ---
st.header("Comparaison des modèles - " + classification)
donnees = comparaison[comparaison["Classification"] == classification]
f1 = donnees.pivot(index="Modèle", columns="Version", values="F1-score")
st.bar_chart(f1, y_label="F1 macro", stack=False)
st.dataframe(donnees.round(4), hide_index=True)

# --- 2. Détail du modèle choisi ---
st.header(modele + " - " + version)
ligne = donnees[(donnees["Modèle"] == modele) & (donnees["Version"] == version)].iloc[0]
metriques = ["Accuracy", "Precision", "Recall", "F1-score"]
for colonne, metrique in zip(st.columns(4), metriques):
    colonne.metric(metrique, round(ligne[metrique], 3))

# --- 3. Matrice de confusion (images enregistrées par les notebooks) ---
prefixe = modele.lower().replace(" ", "_")          # "Logistic Regression" -> "logistic_regression"
if classification == "Binaire":
    fichier = prefixe + "_confusion_binaire.png"    # une seule image pour les deux versions
else:
    fichier = prefixe + "_confusion_multi_" + version.lower().replace(" ", "_") + ".png"
st.subheader("Matrice de confusion")
st.image(str(results_dir / fichier))

# --- 4. Attaques les plus difficiles (multiclasse seulement) ---
if classification == "Multiclasse":
    st.subheader("F1-score par classe (de la plus difficile à la plus facile)")
    par_classe = pd.read_csv(results_dir / ("resultats_" + prefixe + "_par_classe.csv"), index_col=0)
    par_classe.index = par_classe.index.str.replace("Web Attack - ", "Web ")   # noms plus courts
    if version == "Sans PCA":
        scores = par_classe["F1 sans PCA"]
    else:
        scores = par_classe["F1 avec PCA"]
    st.bar_chart(scores.sort_values(), horizontal=True, sort=False)
    st.dataframe(par_classe.round(3))