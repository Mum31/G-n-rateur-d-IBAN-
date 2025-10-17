# 🏦 IBAN Manager Pro

Application professionnelle de génération et vérification d'IBANs français avec interface Streamlit moderne.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

##  Table des matières

- [Vue d'ensemble](#vue-densemble)
- [Architecture du projet](#architecture-du-projet)
- [Fonctionnalités](#fonctionnalités)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [API et Technologies](#api-et-technologies)
- [Structure des données](#structure-des-données)
- [Exemples](#exemples)
- [Contribution](#contribution)
- [License](#license)

##  Vue d'ensemble

IBAN Manager Pro est une application web complète permettant de :
- Calculer des IBANs français à partir de coordonnées bancaires (RIB)
- Vérifier la validité d'IBANs via l'API OpenIBAN
- Traiter plusieurs IBANs en lot
- Consulter l'historique des opérations
- Exporter les résultats au format CSV

##  Architecture du projet

```
scraping/
│
├── .venv/                          # Environnement virtuel Python
│   └── (library root)/             # Bibliothèques installées
│
├── application_rib.py              #  Application Streamlit principale
│
├── generateur_iban.py              #  Version Tkinter (legacy)
│
├── requirements.txt                #  Dépendances du projet
│
├── README.md                       #  Documentation (ce fichier)
│
├── rib_data.txt                    #  Exemple de fichier RIB
│
├── rib_invalide2.txt              #   Exemple de RIB invalide     ``

### Description des fichiers

#### Fichiers principaux

| Fichier | Description | Type |
|---------|-------------|------|
| `application_rib.py` | Application Streamlit avec interface moderne et fonctionnalités avancées | Python / Streamlit |
| `generateur_iban.py` | Version originale avec interface Tkinter (legacy) | Python / Tkinter |
| `requirements.txt` | Liste des dépendances Python nécessaires | Text |
| `README.md` | Documentation complète du projet | Markdown |

#### Fichiers de données

| Fichier | Description | Format |
|---------|-------------|--------|
| `rib_data.txt` | Exemple de fichier RIB valide pour tests | Text |
| `rib_invalide2.txt` | Exemple de fichier RIB invalide pour tests | Text |

##  Fonctionnalités

### 1. **Calcul d'IBAN** 
- Saisie manuelle des coordonnées bancaires (code banque, agence, compte, clé RIB)
- Import de fichiers RIB au format texte
- Calcul automatique de la clé IBAN selon la norme ISO 13616
- Formatage automatique de l'IBAN (groupes de 4 caractères)

### 2. **Vérification d'IBAN** 
- Validation du format de l'IBAN
- Vérification en ligne via l'API OpenIBAN
- Récupération des informations bancaires :
  - Nom de la banque
  - Code BIC/SWIFT
  - Localisation (ville, code postal, pays)
  - Code banque

### 3. **Traitement en lot** 
- Vérification simultanée de plusieurs IBANs
- Barre de progression en temps réel
- Affichage des résultats sous forme de tableau
- Statistiques agrégées (valides/invalides/erreurs)
- Export des résultats au format CSV

### 4. **Historique** 
- Enregistrement de toutes les opérations
- Filtrage par type d'opération
- Horodatage de chaque action
- Export de l'historique en CSV
- Statistiques de l'historique dans la sidebar

### 5. **Interface utilisateur** 
- Design moderne et responsive
- Sidebar avec navigation et statistiques
- Icônes et émojis pour une meilleure UX
- Feedback visuel (success, warning, error)
- CSS personnalisé avec gradients

##  Installation

### Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation des dépendances

1. **Cloner le projet**
```bash
git clone <repository-url>
cd scraping
```

2. **Créer un environnement virtuel** (recommandé)
```bash
python -m venv .venv
```

3. **Activer l'environnement virtuel**

Windows :
```bash
.venv\Scripts\activate
```

Linux/Mac :
```bash
source .venv/bin/activate
```

4. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

### Contenu de `requirements.txt`

```txt
streamlit>=1.28.0
requests>=2.31.0
pandas>=2.0.0
```

##  Utilisation

### Lancer l'application Streamlit

```bash
streamlit run application_rib.py
```

L'application s'ouvrira automatiquement dans votre navigateur par défaut à l'adresse `http://localhost:8501`

### Lancer l'application Tkinter (legacy)

```bash
python generateur_iban.py
```

## 🔧 API et Technologies

### Technologies utilisées

- **[Streamlit](https://streamlit.io/)** - Framework web pour applications data science
- **[Requests](https://requests.readthedocs.io/)** - Bibliothèque HTTP pour Python
- **[Pandas](https://pandas.pydata.org/)** - Manipulation et analyse de données

### API externe

- **[OpenIBAN API](https://openiban.com/)** - Service gratuit de validation d'IBAN
  - Endpoint : `https://openiban.com/validate/{iban}`
  - Paramètres : `getBIC=true&validateBankCode=true`
  - Pas d'authentification requise
  - Limite de taux : raisonnable pour usage normal

### Algorithme de calcul IBAN

L'application utilise l'algorithme standard de calcul de clé IBAN :

1. Concaténer : Code banque + Code agence + Numéro de compte + Clé RIB + "FR00"
2. Remplacer les lettres par des chiffres (A=10, B=11, ..., Z=35)
3. Calculer le modulo 97 du nombre obtenu
4. Clé IBAN = 98 - reste

```python
def calcul_cle_iban(banque, agence, compte, cle_rib):
    iban_artificiel = banque + agence + compte + cle_rib + "FR00"
    iban_numeric = lettre_vers_chiffre(iban_artificiel)
    
    reste = 0
    while iban_numeric:
        bloc = str(reste) + iban_numeric[:9]
        reste = int(bloc) % 97
        iban_numeric = iban_numeric[9:]
    
    cle_iban = 98 - reste
    return str(cle_iban).zfill(2)
```

##  Structure des données

### Format fichier RIB (`rib_data.txt`)

```
Code banque: 30004
Code agence: 00123
Numéro de compte: 00000123456
Chiffre d'indicatif national: 25
```

### Structure historique (session state)

```python
{
    'date': '2025-10-17 14:30:45',
    'iban': 'FR7630004001230000012345625',
    'type': 'Calculé',  # ou 'Vérifié', 'Calculé (fichier)'
    'valide': True,     # Pour les vérifications
    'banque': '30004',
    'agence': '00123',
    'bic': 'BNPAFRPPXXX'  # Pour les vérifications
}
```

### Réponse API OpenIBAN

```json
{
    "valid": true,
    "countryCode": "FR",
    "bankData": {
        "name": "BNP Paribas",
        "bic": "BNPAFRPPXXX",
        "bankCode": "30004",
        "city": "Paris",
        "zip": "75009"
    }
}
```

##  Exemples

### Exemple 1 : Calculer un IBAN

```python
# Coordonnées bancaires
Code banque: 30004
Code agence: 00123
Numéro de compte: 00000123456
Clé RIB: 25

# IBAN généré
FR76 3000 4001 2300 0001 2345 625
```

### Exemple 2 : Vérifier un IBAN

```python
# IBAN à vérifier
DE89 3704 0044 0532 0130 00

# Résultat
✅ IBAN VALIDE
Banque: Commerzbank
BIC: COBADEFFXXX
Ville: Cologne
```

### Exemple 3 : Traitement en lot

```python
# Entrée (plusieurs IBANs)
FR76 3000 4001 2300 0001 2345 625
DE89 3704 0044 0532 0130 00
GB29 NWBK 6016 1331 9268 19

# Résultat
| IBAN | Valide | Banque | BIC | Pays |
|------|--------|--------|-----|------|
| FR76... | ✅ | BNP Paribas | BNPA... | FR |
| DE89... | ✅ | Commerzbank | COBA... | DE |
| GB29... | ✅ | NatWest | NWBK... | GB |
```

##  Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :

1. Fork le projet
2. Créer une branche pour votre fonctionnalité (`git checkout -b feature/AmazingFeature`)
3. Commit vos changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

##  License

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

##  Sécurité et confidentialité

- Cette application est destinée à des fins de validation uniquement
- Les données ne sont pas stockées en dehors de la session
- Aucune donnée bancaire n'est transmise à des tiers (hormis OpenIBAN pour validation)
- L'historique est stocké uniquement dans la session Streamlit (volatil)

##  Support

Pour toute question ou problème :
- Ouvrir une issue sur GitHub
- Consulter la documentation de [Streamlit](https://docs.streamlit.io/)
- Consulter la documentation de [OpenIBAN](https://openiban.com/)

##  Ressources

- [Norme IBAN (ISO 13616)](https://www.iso.org/standard/81090.html)
- [Structure IBAN France](https://fr.iban.com/structure)
- [Documentation Streamlit](https://docs.streamlit.io/)
- [OpenIBAN API Documentation](https://openiban.com/)

---

