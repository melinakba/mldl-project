# Détection d'intrusions dans les réseaux informatiques

Projet du module Machine Learning et Deep Learning (Projet MLDP, Dr. Riadh Bouarroudj).

L'objectif est de reconnaître les attaques dans du trafic réseau. Chaque ligne du dataset [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) décrit un flux, c'est-à-dire un échange entre deux machines, avec 78 mesures (durée, nombre de paquets, tailles, etc.) et un label.

Nous traitons deux problèmes :

- **Classification binaire** : le flux est-il normal (BENIGN) ou malveillant (ATTACK) ?
- **Classification multiclasse** : à laquelle des 15 classes appartient-il (BENIGN et 14 types d'attaques) ?

Pour chaque problème, nous comparons trois modèles (Logistic Regression, LightGBM et MLP) sur deux versions des données : sans PCA et avec PCA.

## Démarche

```mermaid
flowchart TD
    A[8 fichiers CSV] --> B[Nettoyage des lignes]
    B --> C[Séparation stratifiée train / test]
    C --> D[Suppression des colonnes inutiles<br>log1p et standardisation]
    D --> E[Sans PCA : 20 meilleures features]
    D --> F[Avec PCA : 11 composantes]
    E --> G[Logistic Regression, LightGBM, MLP]
    F --> G
    G --> H[Évaluation sur le test et comparaison]
```

| Étape | Choix |
| --- | --- |
| Nettoyage | Suppression des doublons, des valeurs manquantes ou infinies et des durées négatives |
| Séparation | 80 % / 20 % stratifiée, puis train réduit à 219 523 lignes (nombre imposé). Le test garde 504 139 lignes |
| Colonnes supprimées | Constantes, quasi-constantes (même valeur dans au moins 99,9 % des lignes) et corrélées à plus de 0,95 |
| Sans PCA | `SelectKBest` : les 20 features qui séparent le mieux les classes |
| Avec PCA | 11 composantes (nombre imposé), calculées à partir de toutes les colonnes standardisées |
| Déséquilibre des classes | Poids des classes et F1-score macro |
| Hyperparamètres | Cross-validation à 3 folds sur le train, pour LightGBM et le MLP |

Les prétraitements sont appris uniquement sur le train, puis appliqués au test, pour éviter toute fuite de données (data leakage).

## Organisation du projet

```
mldl-project/
├── README.md
├── requirements.txt
├── dashboard.py                      tableau de bord Streamlit
├── data/                             non versionné : fichiers trop volumineux
│   ├── raw/                          les 8 fichiers CSV d'origine
│   └── processed/                    fichiers créés par le notebook 01
├── notebooks/
│   ├── 01_preprocessing.ipynb        exploration et préparation des données
│   ├── 02_logistic_regression.ipynb  modèle de référence
│   ├── 03_lightgbm.ipynb             LightGBM et recherche des hyperparamètres
│   └── 04_mlp.ipynb                  MLP (Keras) et comparaison des trois modèles
├── results/                          tableaux et figures
└── report/                           rapport PDF
```

## Installation

Il faut Python 3 et environ 2 Go de mémoire rien que pour charger le dataset complet (davantage pendant le traitement).

1. Se placer dans le dossier du projet et créer un environnement virtuel :

   ```bash
   python -m venv .venv
   ```

2. L'activer :

   ```bash
   .venv\Scripts\activate         # Windows
   source .venv/bin/activate      # Linux / macOS
   ```

3. Installer les bibliothèques :

   ```bash
   pip install -r requirements.txt
   ```

## Données

Le dataset n'est pas dans ce dépôt. Pour l'obtenir :

1. Ouvrir la [page de CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) et suivre le lien de téléchargement en bas de page.
2. Télécharger `MachineLearningCSV.zip` et le décompresser.
3. Créer le dossier `data/raw/` et y placer les 8 fichiers CSV, sans sous-dossier.

## Exécution

Lancer Jupyter depuis le dossier du projet :

```bash
jupyter notebook
```

Exécuter ensuite les notebooks **dans l'ordre** :

| Ordre | Notebook | Ce qu'il utilise | Ce qu'il produit |
| --- | --- | --- | --- |
| 1 | `01_preprocessing` | `data/raw/` | Les fichiers train et test (sans et avec PCA) et les poids des classes, dans `data/processed/` |
| 2 | `02_logistic_regression` | `data/processed/` | Scores et figures dans `results/` |
| 3 | `03_lightgbm` | `data/processed/` | Scores et figures dans `results/` |
| 4 | `04_mlp` | `data/processed/` et les scores de 02 et 03 | Scores et figures du MLP, comparaison des trois modèles |

Les notebooks 03 et 04 sont les plus longs, car la cross-validation entraîne chaque modèle de nombreuses fois.

## Tableau de bord

Quand les quatre notebooks ont été exécutés, lancer depuis le dossier du projet :

```bash
streamlit run dashboard.py
```

La page s'ouvre dans le navigateur. Elle lit seulement le dossier `results/` : le dataset n'est pas nécessaire.

## Résultats

![Comparaison des trois modèles](results/comparaison_modeles.png)

| Fichier de `results/` | Contenu |
| --- | --- |
| `comparaison_modeles.csv` | Scores de tous les modèles, en binaire et en multiclasse |
| `resultats_<modele>.csv` | Scores d'un modèle, sans et avec PCA |
| `resultats_<modele>_par_classe.csv` | Scores pour chacune des 15 classes |
| `<modele>_confusion_*.png` | Matrices de confusion |
| `logistic_regression_poids.png`, `lightgbm_importance.png` | Features qui comptent le plus pour ces deux modèles |
| `distribution_classes.png` | Nombre de flux par classe dans le dataset brut |
| `mlp_courbes.png` | Courbes d'apprentissage du MLP |

`<modele>` vaut `logistic_regression`, `lightgbm` ou `mlp`.

Le F1-score macro est la mesure principale. Après nettoyage, environ 83 % des flux sont normaux : un modèle qui répond toujours BENIGN aurait donc une accuracy de 83 % sans détecter une seule attaque. Le F1 macro donne la même importance à chaque classe.

## Limites

- Certaines attaques sont très rares : le train ne contient que 3 exemples d'Infiltration, 2 de Sql Injection et 1 de Heartbleed. Leurs scores sont à lire avec prudence.
- Le train et le test viennent des mêmes journées de capture. Les performances sur un autre réseau pourraient être plus faibles.
- Les données datent de 2017. Pour un usage réel, il faudrait réentraîner les modèles sur du trafic récent.


