import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import json
import re

# Configuration de la page
st.set_page_config(
    page_title="IBAN Manager Pro",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS personnalisé
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stAlert {
        border-radius: 10px;
    }
    .iban-result {
        font-size: 1.5rem;
        font-weight: bold;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)


# ------------------- Fonctions de calcul IBAN -------------------
def lettre_vers_chiffre(s):
    result = ""
    for c in s:
        if c.isalpha():
            result += str(ord(c.upper()) - 55)
        else:
            result += c
    return result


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


def verifier_iban_api(iban):
    try:
        url = f"https://openiban.com/validate/{iban}?getBIC=true&validateBankCode=true"
        response = requests.get(url, timeout=10)
        data = response.json()
        return data
    except Exception as e:
        return {"error": str(e)}


def formater_iban(iban):
    """Formate l'IBAN par groupes de 4 caractères"""
    iban = iban.replace(" ", "")
    return " ".join([iban[i:i + 4] for i in range(0, len(iban), 4)])


def valider_format_iban(iban):
    """Valide le format basique de l'IBAN"""
    iban = iban.replace(" ", "")
    pattern = r'^[A-Z]{2}[0-9]{2}[A-Z0-9]+$'
    return re.match(pattern, iban) is not None


def lire_rib_fichier(fichier):
    """Lit un fichier RIB uploadé"""
    try:
        content = fichier.getvalue().decode("utf-8")
        rib_data = {}
        for line in content.split('\n'):
            line = line.strip()
            if not line:
                continue
            if "Code banque" in line:
                rib_data["banque"] = line.split()[-1]
            elif "Code agence" in line:
                rib_data["agence"] = line.split()[-1]
            elif "Numéro de compte" in line:
                rib_data["compte"] = line.split()[-1]
            elif "Chiffre d'indicatif national" in line:
                rib_data["cle_rib"] = line.split()[-1]
        return rib_data
    except Exception as e:
        return {"error": str(e)}


# ------------------- Initialisation de la session -------------------
if 'historique' not in st.session_state:
    st.session_state.historique = []
if 'iban_actuel' not in st.session_state:
    st.session_state.iban_actuel = ""
if 'mode' not in st.session_state:
    st.session_state.mode = "Calcul RIB"

# ------------------- Sidebar -------------------
with st.sidebar:

    st.title("IBAN Manager Pro")
    st.markdown("---")

    mode = st.radio(
        "Mode d'utilisation",
        ["Calcul RIB", "Vérification IBAN", "Traitement en lot", "Historique"],
        key="mode_selection"
    )
    st.session_state.mode = mode

    st.markdown("---")
    st.markdown("###Statistiques")
    st.metric("IBANs vérifiés", len(st.session_state.historique))

    if st.session_state.historique:
        valides = sum(1 for h in st.session_state.historique if h.get('valide', False))
        st.metric("Taux de validité", f"{(valides / len(st.session_state.historique) * 100):.1f}%")

    st.markdown("---")
    if st.button(" Effacer l'historique"):
        st.session_state.historique = []
        st.rerun()

# ------------------- En-tête principal -------------------
st.markdown('<p class="main-header">🏦 Générateur et Vérificateur IBAN Professionnel</p>', unsafe_allow_html=True)

# ------------------- Mode Calcul RIB -------------------
if st.session_state.mode == "Calcul RIB":
    st.markdown("### Calculer un IBAN à partir d'un RIB")

    tab1, tab2 = st.tabs(["Saisie Manuelle", "Import Fichier"])

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            banque = st.text_input("Code Banque (5 chiffres)", max_chars=5, help="Ex: 30004")
            compte = st.text_input("Numéro de compte (11 caractères)", max_chars=11, help="Ex: 00000123456")

        with col2:
            agence = st.text_input("Code Agence (5 chiffres)", max_chars=5, help="Ex: 00123")
            cle_rib = st.text_input("Clé RIB (2 chiffres)", max_chars=2, help="Ex: 25")

        if st.button("Calculer l'IBAN", type="primary", use_container_width=True):
            if all([banque, agence, compte, cle_rib]):
                try:
                    cle_iban = calcul_cle_iban(banque, agence, compte, cle_rib)
                    iban = f"FR{cle_iban}{banque}{agence}{compte}{cle_rib}"
                    st.session_state.iban_actuel = iban

                    st.markdown(f'<div class="iban-result">{formater_iban(iban)}</div>', unsafe_allow_html=True)

                    col1, col2, col3 = st.columns(3)
                    with col2:
                        st.success("✅ IBAN calculé avec succès!")

                    # Ajout à l'historique
                    st.session_state.historique.append({
                        'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'iban': iban,
                        'type': 'Calculé',
                        'banque': banque,
                        'agence': agence
                    })

                except Exception as e:
                    st.error(f"❌ Erreur lors du calcul : {e}")
            else:
                st.warning("⚠️ Veuillez remplir tous les champs")

    with tab2:
        uploaded_file = st.file_uploader("Télécharger un fichier RIB (.txt)", type=['txt'])

        if uploaded_file:
            rib_data = lire_rib_fichier(uploaded_file)

            if "error" in rib_data:
                st.error(f"❌ Erreur lors de la lecture : {rib_data['error']}")
            else:
                st.success("✅ Fichier RIB chargé avec succès")

                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**Code Banque:** {rib_data.get('banque', 'N/A')}")
                    st.info(f"**Numéro de compte:** {rib_data.get('compte', 'N/A')}")
                with col2:
                    st.info(f"**Code Agence:** {rib_data.get('agence', 'N/A')}")
                    st.info(f"**Clé RIB:** {rib_data.get('cle_rib', 'N/A')}")

                if st.button(" Calculer l'IBAN depuis le fichier", type="primary"):
                    try:
                        cle_iban = calcul_cle_iban(
                            rib_data['banque'],
                            rib_data['agence'],
                            rib_data['compte'],
                            rib_data['cle_rib']
                        )
                        iban = f"FR{cle_iban}{rib_data['banque']}{rib_data['agence']}{rib_data['compte']}{rib_data['cle_rib']}"
                        st.session_state.iban_actuel = iban

                        st.markdown(f'<div class="iban-result">{formater_iban(iban)}</div>', unsafe_allow_html=True)
                        st.success("✅ IBAN calculé avec succès!")

                        st.session_state.historique.append({
                            'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            'iban': iban,
                            'type': 'Calculé (fichier)',
                            'banque': rib_data['banque'],
                            'agence': rib_data['agence']
                        })

                    except Exception as e:
                        st.error(f"❌ Erreur lors du calcul : {e}")

# ------------------- Mode Vérification IBAN -------------------
elif st.session_state.mode == "Vérification IBAN":
    st.markdown("### Vérifier un IBAN existant")

    iban_input = st.text_input(
        "Entrez l'IBAN à vérifier",
        value=st.session_state.iban_actuel,
        placeholder="FR76 3000 4000 0100 0123 4567 89",
        help="Format: 2 lettres pays + 2 chiffres clé + code BBAN"
    )

    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        verifier_btn = st.button("Vérifier l'IBAN", type="primary", use_container_width=True)

    if verifier_btn:
        if iban_input:
            iban_clean = iban_input.replace(" ", "")

            # Validation format
            if not valider_format_iban(iban_clean):
                st.error("❌ Format d'IBAN invalide")
            else:
                with st.spinner("Vérification en cours via OpenIBAN..."):
                    result = verifier_iban_api(iban_clean)

                    if "error" in result:
                        st.error(f"⚠️ Erreur de connexion : {result['error']}")
                    else:
                        if result.get("valid", False):
                            st.success("✅ IBAN VALIDE")

                            bank_data = result.get("bankData", {})

                            col1, col2 = st.columns(2)

                            with col1:
                                st.markdown("####  Informations Bancaires")
                                st.info(f"**Banque:** {bank_data.get('name', 'N/A')}")
                                st.info(f"**BIC/SWIFT:** {bank_data.get('bic', 'N/A')}")
                                st.info(f"**Code Banque:** {bank_data.get('bankCode', 'N/A')}")

                            with col2:
                                st.markdown("####  Localisation")
                                st.info(f"**Ville:** {bank_data.get('city', 'N/A')}")
                                st.info(f"**Code Postal:** {bank_data.get('zip', 'N/A')}")
                                st.info(f"**Pays:** {result.get('countryCode', 'N/A')}")

                            # Ajout à l'historique
                            st.session_state.historique.append({
                                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'iban': iban_clean,
                                'type': 'Vérifié',
                                'valide': True,
                                'banque': bank_data.get('name', 'N/A'),
                                'bic': bank_data.get('bic', 'N/A')
                            })

                        else:
                            st.error("❌ IBAN INVALIDE")
                            messages = result.get("messages", ["Aucune raison fournie"])

                            st.markdown("#### Raisons de l'invalidité:")
                            for msg in messages:
                                st.warning(f"• {msg}")

                            st.session_state.historique.append({
                                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'iban': iban_clean,
                                'type': 'Vérifié',
                                'valide': False
                            })
        else:
            st.warning("⚠️ Veuillez entrer un IBAN")

# ------------------- Mode Traitement en lot -------------------
elif st.session_state.mode == "Traitement en lot":
    st.markdown("### Vérification en lot d'IBANs")

    st.info("💡 Entrez plusieurs IBANs (un par ligne) pour une vérification groupée")

    ibans_texte = st.text_area(
        "Liste d'IBANs à vérifier",
        height=200,
        placeholder="FR76 3000 4000 0100 0123 4567 89\nDE89 3704 0044 0532 0130 00\nGB29 NWBK 6016 1331 9268 19"
    )

    if st.button(" Vérifier tous les IBANs", type="primary"):
        if ibans_texte:
            ibans = [iban.strip().replace(" ", "") for iban in ibans_texte.split('\n') if iban.strip()]

            progress_bar = st.progress(0)
            status_text = st.empty()

            resultats = []

            for i, iban in enumerate(ibans):
                status_text.text(f"Vérification de l'IBAN {i + 1}/{len(ibans)}...")

                if valider_format_iban(iban):
                    result = verifier_iban_api(iban)

                    if "error" not in result:
                        bank_data = result.get("bankData", {})
                        resultats.append({
                            'IBAN': formater_iban(iban),
                            'Valide': '✅' if result.get("valid", False) else '❌',
                            'Banque': bank_data.get('name', 'N/A'),
                            'BIC': bank_data.get('bic', 'N/A'),
                            'Pays': result.get('countryCode', 'N/A')
                        })
                    else:
                        resultats.append({
                            'IBAN': formater_iban(iban),
                            'Valide': '⚠️',
                            'Banque': 'Erreur API',
                            'BIC': 'N/A',
                            'Pays': 'N/A'
                        })
                else:
                    resultats.append({
                        'IBAN': formater_iban(iban),
                        'Valide': '❌',
                        'Banque': 'Format invalide',
                        'BIC': 'N/A',
                        'Pays': 'N/A'
                    })

                progress_bar.progress((i + 1) / len(ibans))

            status_text.text("✅ Vérification terminée!")

            # Affichage des résultats
            df = pd.DataFrame(resultats)
            st.dataframe(df, use_container_width=True)

            # Statistiques
            col1, col2, col3 = st.columns(3)
            with col1:
                valides = df[df['Valide'] == '✅'].shape[0]
                st.metric("IBANs valides", valides)
            with col2:
                invalides = df[df['Valide'] == '❌'].shape[0]
                st.metric("IBANs invalides", invalides)
            with col3:
                erreurs = df[df['Valide'] == '⚠️'].shape[0]
                st.metric("Erreurs", erreurs)

            # Export CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                "Télécharger les résultats (CSV)",
                csv,
                "verification_ibans.csv",
                "text/csv",
                key='download-csv'
            )
        else:
            st.warning("⚠️ Veuillez entrer au moins un IBAN")

# ------------------- Mode Historique -------------------
elif st.session_state.mode == "Historique":
    st.markdown("###  Historique des opérations")

    if st.session_state.historique:
        df_hist = pd.DataFrame(st.session_state.historique)

        # Filtres
        col1, col2 = st.columns(2)
        with col1:
            type_filtre = st.multiselect(
                "Filtrer par type",
                options=df_hist['type'].unique(),
                default=df_hist['type'].unique()
            )

        df_filtre = df_hist[df_hist['type'].isin(type_filtre)]

        st.dataframe(df_filtre, use_container_width=True)

        # Export
        csv = df_filtre.to_csv(index=False).encode('utf-8')
        st.download_button(
            " Exporter l'historique (CSV)",
            csv,
            f"historique_iban_{datetime.now().strftime('%Y%m%d')}.csv",
            "text/csv"
        )
    else:
        st.info(" Aucune opération dans l'historique")

# ------------------- Footer -------------------
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>🔐 Application sécurisée | API OpenIBAN | Développé avec Streamlit</p>
        <p style='font-size: 0.8rem;'>⚠️ Cette application est destinée à des fins de validation uniquement</p>
    </div>
""", unsafe_allow_html=True)