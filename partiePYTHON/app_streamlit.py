
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# =====================================================
# ALABOUTIQUE - CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ALABOUTIQUE | Administration",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

CATALOGUE_URL = "http://127.0.0.1:5001"
VENTES_URL = "http://127.0.0.1:5002"
STATISTIQUES_URL = "http://127.0.0.1:5003"

# =====================================================
# PALETTE FEMININE LUXURY
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --cream: #FBF7F4;
    --white: #FFFFFF;
    --pink: #F1DFE1;
    --rose: #D7AEB5;
    --dusty: #B9828D;
    --burgundy: #713B46;
    --dark: #35252A;
    --muted: #927D80;
    --border: #EDE2DF;
    --green: #6E927A;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--cream);
    color: var(--dark);
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #F4E9E8;
    border-right: 1px solid #E9D9D8;
}

section[data-testid="stSidebar"] > div {
    padding: 1.5rem 1rem;
}

.brand-logo {
    font-family: 'Playfair Display', serif;
    font-size: 31px;
    font-weight: 700;
    color: #713B46;
    letter-spacing: 2px;
    text-align: center;
    padding: 15px 0 4px 0;
}

.brand-subtitle {
    text-align: center;
    color: #A17D83;
    font-size: 10px;
    letter-spacing: 4px;
    margin-bottom: 30px;
}

.sidebar-caption {
    color: #A17D83;
    font-size: 10px;
    letter-spacing: 2px;
    font-weight: 700;
    margin: 18px 0 8px 8px;
}

/* TITLES */

.page-title {
    font-family: 'Playfair Display', serif;
    font-size: 36px;
    color: #713B46;
    font-weight: 600;
    margin-bottom: 2px;
}

.page-subtitle {
    color: #9C8588;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 23px;
    color: #713B46;
    margin: 20px 0 12px 0;
}

/* DASHBOARD CARDS */

.stat-card {
    background: #FFFFFF;
    border: 1px solid #EFE3E0;
    border-radius: 18px;
    padding: 21px;
    min-height: 135px;
    box-shadow: 0 5px 20px rgba(113,59,70,0.035);
    transition: all 0.25s ease;
}

.stat-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 25px rgba(113,59,70,0.09);
}

.stat-icon {
    font-size: 23px;
    margin-bottom: 12px;
}

.stat-label {
    color: #9B8588;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
}

.stat-value {
    color: #713B46;
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    font-weight: 700;
    margin-top: 5px;
}

.welcome-card {
    background: linear-gradient(120deg, #713B46, #9D6873);
    color: white;
    border-radius: 22px;
    padding: 30px;
    margin: 10px 0 25px 0;
}

.welcome-title {
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    margin-bottom: 8px;
}

.welcome-text {
    color: #F4E7E8;
    font-size: 14px;
}

/* BUTTONS */

.stButton > button {
    background: #713B46;
    color: white;
    border: 1px solid #713B46;
    border-radius: 11px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #945D68;
    border-color: #945D68;
    color: white;
    transform: translateY(-2px);
}

.stDownloadButton > button {
    background: #713B46;
    color: white;
    border-radius: 11px;
    border: none;
}

/* INPUTS */

.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background: white;
    border-radius: 10px;
    border-color: #E8D8D7;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #EFE3E0;
    border-radius: 17px;
    padding: 20px;
}

/* TABLES */

div[data-testid="stDataFrame"] {
    border: 1px solid #EFE3E0;
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #EFE3E0;
    padding: 15px;
    border-radius: 14px;
}

/* TABS */

button[data-baseweb="tab"] {
    color: #927D80;
    font-weight: 600;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #713B46;
}

/* ALERT */

.alert-card {
    background: #FFF8F5;
    border: 1px solid #F0D8D1;
    border-left: 5px solid #C47B78;
    border-radius: 12px;
    padding: 15px 18px;
    margin-bottom: 10px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #B49DA0;
    font-size: 11px;
    padding: 30px 0 10px 0;
    letter-spacing: 1px;
}

hr {
    border-color: #EDE2DF;
}

/* ==========================================
   ALABOUTIQUE - SOFT ANIMATIONS
========================================== */

/* Smooth page appearance */
@keyframes pageReveal {
    from {
        opacity: 0;
        transform: translateY(18px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.main .block-container {
    animation: pageReveal 0.75s ease-out;
}

/* Elegant floating welcome card */
@keyframes softFloat {
    0%, 100% {
        transform: translateY(0);
    }
    50% {
        transform: translateY(-5px);
    }
}

.welcome-card {
    animation: pageReveal 0.8s ease-out,
               softFloat 5s ease-in-out 1s infinite;
    box-shadow: 0 12px 35px rgba(113,59,70,0.12);
    position: relative;
    overflow: hidden;
}

/* Decorative shine */
.welcome-card::after {
    content: "";
    position: absolute;
    top: -50%;
    left: -70%;
    width: 35%;
    height: 200%;
    background: rgba(255,255,255,0.12);
    transform: rotate(25deg);
    animation: shine 7s ease-in-out infinite;
}

@keyframes shine {
    0%, 65% {
        left: -70%;
    }
    100% {
        left: 140%;
    }
}

/* Stat cards animation */
.stat-card {
    animation: cardReveal 0.65s ease both;
    transition: transform 0.3s ease,
                box-shadow 0.3s ease,
                border-color 0.3s ease;
}

@keyframes cardReveal {
    from {
        opacity: 0;
        transform: translateY(25px) scale(0.97);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.stat-card:hover {
    transform: translateY(-7px) scale(1.015);
    border-color: #D7AEB5;
    box-shadow: 0 15px 30px rgba(113,59,70,0.13);
}

/* Sidebar smooth links */
section[data-testid="stSidebar"] label {
    transition: all 0.25s ease;
}

section[data-testid="stSidebar"] label:hover {
    color: #713B46 !important;
    transform: translateX(5px);
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    transition: all 0.3s ease !important;
    position: relative;
    overflow: hidden;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(113,59,70,0.2);
}

/* Inputs */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    transition: all 0.25s ease;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color: #B9828D !important;
    box-shadow: 0 0 0 3px rgba(185,130,141,0.13);
}

/* Tables */
div[data-testid="stDataFrame"] {
    animation: pageReveal 0.7s ease;
    transition: box-shadow 0.3s ease;
}

div[data-testid="stDataFrame"]:hover {
    box-shadow: 0 8px 25px rgba(113,59,70,0.07);
}

/* Section titles */
.section-title {
    animation: pageReveal 0.7s ease;
}

/* Alert cards */
.alert-card {
    animation: cardReveal 0.6s ease both;
    transition: transform 0.25s ease,
                box-shadow 0.25s ease;
}

.alert-card:hover {
    transform: translateX(5px);
    box-shadow: 0 7px 20px rgba(113,59,70,0.08);
}

/* Brand logo */
.brand-logo {
    animation: logoAppear 1s ease;
}

@keyframes logoAppear {
    from {
        opacity: 0;
        letter-spacing: 8px;
        transform: scale(0.94);
    }
    to {
        opacity: 1;
        letter-spacing: 2px;
        transform: scale(1);
    }
}

/* Respect reduced motion preference */
@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}

/* =====================================
   CUTE DETAILS - ALABOUTIQUE 🎀
===================================== */

/* 1. Little floating decorative hearts */
.page-title::after {
    content: " ♡";
    color: #C58D9A;
    font-size: 22px;
    display: inline-block;
    animation: tinyHeart 2.5s ease-in-out infinite;
}

@keyframes tinyHeart {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.2); }
}

/* 2. Cute hover on logo */
.brand-logo {
    transition: all 0.35s ease;
    cursor: default;
}

.brand-logo:hover {
    transform: scale(1.04);
    text-shadow: 0 4px 15px rgba(185,130,141,0.3);
}

/* 3. Soft pastel separator */
hr {
    border: none !important;
    height: 1px;
    background: linear-gradient(
        to right,
        transparent,
        #D7AEB5,
        #F1DFE1,
        transparent
    ) !important;
    margin: 25px 0 !important;
}

/* 4. Cute button shine */
.stButton > button::before {
    content: "♡";
    margin-right: 8px;
    color: #F3DADD;
    transition: all 0.3s ease;
}

.stButton > button:hover::before {
    color: white;
    transform: rotate(-15deg);
}

/* 5. Rounded feminine inputs */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    border-radius: 14px !important;
}

/* 6. Soft tab design */
button[data-baseweb="tab"] {
    border-radius: 12px 12px 0 0;
    transition: all 0.3s ease;
}

button[data-baseweb="tab"]:hover {
    background: #F4E8E8;
}

/* 7. Little sparkle footer */
.footer::before {
    content: "✧ ";
    color: #C58D9A;
}

.footer::after {
    content: " ✧";
    color: #C58D9A;
}

/* 8. Cute alert appearance */
.alert-card {
    border-radius: 16px;
    background: linear-gradient(110deg, #FFF9F7, #F9EEEE);
}

/* 9. Gentle selection highlight */
::selection {
    background: #E8C8CE;
    color: #713B46;
}

/* 10. Smooth page scrolling */
html {
    scroll-behavior: smooth;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# API FUNCTIONS
# =====================================================

def api_get(url):
    try:
        response = requests.get(url, timeout=8)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)
    except ValueError:
        return None, "Réponse JSON invalide."


def api_post(url, data):
    try:
        response = requests.post(url, json=data, timeout=8)
        response.raise_for_status()
        try:
            return response.json(), None
        except ValueError:
            return {}, None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def api_delete(url):
    try:
        response = requests.delete(url, timeout=8)
        response.raise_for_status()
        return True, None
    except requests.exceptions.RequestException as e:
        return False, str(e)


def extract_list(data, key):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        if isinstance(data.get(key), list):
            return data[key]

        for value in data.values():
            if isinstance(value, list):
                return value

    return []


def get_records(url, key):
    data, error = api_get(url)
    if error:
        return [], error
    return extract_list(data, key), None


def show_error(message):
    st.error(f"Une erreur est survenue : {message}")


def format_money(value):
    try:
        return f"{float(value):,.2f} DT"
    except (ValueError, TypeError):
        return "0.00 DT"


def get_field(item, *names, default=""):
    for name in names:
        if isinstance(item, dict) and item.get(name) is not None:
            return item[name]
    return default


def page_header(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>'
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def stat_card(icon, label, value):
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-icon">{icon}</div>
        <div class="stat-label">{label}</div>
        <div class="stat-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:
    st.markdown('<div class="brand-logo">ALABOUTIQUE</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">BEAUTY IN EVERY DETAIL</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="sidebar-caption">ESPACE ADMINISTRATION</div>',
                unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Catalogue",
            "Clients",
            "Commandes",
            "Alertes de Stock",
            "Facturation PDF",
            "Historique Clients"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#A17D83;font-size:12px;'>"
        "✿ Collection & élégance ✿</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<div style='text-align:center;color:#B49DA0;font-size:10px;"
        "margin-top:25px;'>ALABOUTIQUE © 2026</div>",
        unsafe_allow_html=True
    )


# =====================================================
# DASHBOARD
# =====================================================

if page == "Dashboard":

    page_header(
        "Dashboard",
        "Bienvenue dans votre espace de gestion ALABOUTIQUE."
    )

    st.markdown("""
    <div class="welcome-card">
        <div class="welcome-title">Bienvenue chez ALABOUTIQUE 🌸</div>
        <div class="welcome-text">
            Gérez votre boutique avec élégance.
            Consultez vos ventes, vos produits et vos clients en un seul endroit.
        </div>
    </div>
    """, unsafe_allow_html=True)

    stats, error = api_get(f"{STATISTIQUES_URL}/statistiques")

    if error:
        show_error(error)
    else:
        stats = stats if isinstance(stats, dict) else {}

        c1, c2, c3 = st.columns(3)
        with c1:
            stat_card("🛍️", "PRODUITS",
                      get_field(stats, "nombre_produits", default=0))
        with c2:
            stat_card("👥", "CLIENTS",
                      get_field(stats, "nombre_clients", default=0))
        with c3:
            stat_card("📦", "COMMANDES",
                      get_field(stats, "nombre_commandes", default=0))

        st.write("")

        c4, c5, c6 = st.columns(3)
        with c4:
            stat_card("💰", "CHIFFRE D'AFFAIRES",
                      format_money(get_field(stats, "chiffre_affaires", default=0)))
        with c5:
            stat_card("🏬", "FOURNISSEURS",
                      get_field(stats, "nombre_fournisseurs", default=0))
        with c6:
            stat_card("📊", "STOCK TOTAL",
                      get_field(stats, "stock_total", default=0))

        st.markdown('<div class="section-title">Produits les plus vendus</div>',
                    unsafe_allow_html=True)

        top_products = get_field(stats, "top_produits", default=[])

        if top_products:
            df = pd.DataFrame(top_products)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Aucune vente enregistrée pour le moment.")

    st.markdown("---")
    st.caption(
        f"Dernière consultation : {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
    )


# =====================================================
# CATALOGUE
# =====================================================

elif page == "Catalogue":

    page_header(
        "Notre Catalogue",
        "Gérez vos produits et vos fournisseurs."
    )

    tab1, tab2 = st.tabs(["🌸 Produits", "🏢 Fournisseurs"])

    with tab1:

        produits, error = get_records(
            f"{CATALOGUE_URL}/produits", "produits"
        )

        if error:
            show_error(error)
        else:
            st.markdown(
                f'<div class="section-title">Collection de produits ({len(produits)})</div>',
                unsafe_allow_html=True
            )

            if produits:
                df = pd.DataFrame(produits)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("Aucun produit dans le catalogue.")

        st.markdown("---")
        st.markdown('<div class="section-title">Ajouter un produit</div>',
                    unsafe_allow_html=True)

        fournisseurs, error_f = get_records(
            f"{CATALOGUE_URL}/fournisseurs", "fournisseurs"
        )

        if error_f:
            show_error(error_f)

        with st.form("form_produit", clear_on_submit=True):
            nom = st.text_input("Nom du produit")
            famille = st.text_input("Famille / Catégorie")

            col1, col2 = st.columns(2)
            with col1:
                prix = st.number_input("Prix (DT)", min_value=0.0, step=1.0)
                stock = st.number_input("Stock initial", min_value=0, step=1)
            with col2:
                quantite_minimale = st.number_input(
                    "Quantité minimale", min_value=0, step=1
                )
                depot = st.text_input("Dépôt")

            fournisseur_options = {
                f"{f.get('nom', 'Fournisseur')} (ID: {f.get('id')})": f.get("id")
                for f in fournisseurs
            }

            fournisseur_choisi = st.selectbox(
                "Fournisseur",
                list(fournisseur_options.keys()),
                index=0 if fournisseur_options else None,
                placeholder="Choisir un fournisseur"
            )

            submitted = st.form_submit_button(
                "＋ Ajouter le produit", use_container_width=True
            )

            if submitted:
                if not nom.strip():
                    st.warning("Veuillez saisir le nom du produit.")
                elif not fournisseur_options:
                    st.warning("Ajoutez d'abord un fournisseur.")
                else:
                    payload = {
                        "nom": nom.strip(),
                        "famille": famille.strip(),
                        "prix": prix,
                        "stock": int(stock),
                        "quantite_minimale": int(quantite_minimale),
                        "depot": depot.strip(),
                        "fournisseur_id": fournisseur_options[fournisseur_choisi]
                    }

                    result, err = api_post(
                        f"{CATALOGUE_URL}/produits", payload
                    )

                    if err:
                        show_error(err)
                    else:
                        st.success("Produit ajouté avec succès !")
                        st.rerun()

        if produits:
            st.markdown("---")
            st.markdown('<div class="section-title">Supprimer un produit</div>',
                        unsafe_allow_html=True)

            options = {
                f"{p.get('nom', 'Produit')} (ID: {p.get('id')})": p.get("id")
                for p in produits
            }

            selected_product = st.selectbox(
                "Choisir un produit à supprimer",
                list(options.keys()),
                key="delete_product"
            )

            if st.button("Supprimer le produit"):
                ok, err = api_delete(
                    f"{CATALOGUE_URL}/produits/{options[selected_product]}"
                )
                if err:
                    show_error(err)
                else:
                    st.success("Produit supprimé.")
                    st.rerun()

    with tab2:

        fournisseurs, error = get_records(
            f"{CATALOGUE_URL}/fournisseurs", "fournisseurs"
        )

        if error:
            show_error(error)
        else:
            st.markdown(
                f'<div class="section-title">Nos fournisseurs ({len(fournisseurs)})</div>',
                unsafe_allow_html=True
            )

            if fournisseurs:
                st.dataframe(
                    pd.DataFrame(fournisseurs),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("Aucun fournisseur enregistré.")

        st.markdown("---")
        st.markdown('<div class="section-title">Ajouter un fournisseur</div>',
                    unsafe_allow_html=True)

        with st.form("form_fournisseur", clear_on_submit=True):
            nom_fournisseur = st.text_input("Nom du fournisseur")

            submitted = st.form_submit_button(
                "＋ Ajouter le fournisseur", use_container_width=True
            )

            if submitted:
                if not nom_fournisseur.strip():
                    st.warning("Veuillez saisir le nom du fournisseur.")
                else:
                    result, err = api_post(
                        f"{CATALOGUE_URL}/fournisseurs",
                        {"nom": nom_fournisseur.strip()}
                    )

                    if err:
                        show_error(err)
                    else:
                        st.success("Fournisseur ajouté.")
                        st.rerun()


# =====================================================
# CLIENTS
# =====================================================

elif page == "Clients":

    page_header(
        "Nos Clients",
        "Consultez et gérez les informations de vos clients."
    )

    clients, error = get_records(
        f"{VENTES_URL}/clients", "clients"
    )

    if error:
        show_error(error)
    else:
        c1, c2 = st.columns(2)
        with c1:
            stat_card("👥", "TOTAL CLIENTS", len(clients))
        with c2:
            stat_card("💌", "ESPACE CLIENT", "ALABOUTIQUE")

        st.markdown('<div class="section-title">Liste des clients</div>',
                    unsafe_allow_html=True)

        if clients:
            st.dataframe(
                pd.DataFrame(clients),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Aucun client enregistré.")

    st.markdown("---")
    st.markdown('<div class="section-title">Ajouter un client</div>',
                unsafe_allow_html=True)

    with st.form("form_client", clear_on_submit=True):
        nom_client = st.text_input("Nom complet")
        email_client = st.text_input("Adresse e-mail")

        submitted = st.form_submit_button(
            "＋ Ajouter le client", use_container_width=True
        )

        if submitted:
            if not nom_client.strip() or not email_client.strip():
                st.warning("Veuillez remplir tous les champs.")
            else:
                result, err = api_post(
                    f"{VENTES_URL}/clients",
                    {
                        "nom": nom_client.strip(),
                        "email": email_client.strip()
                    }
                )

                if err:
                    show_error(err)
                else:
                    st.success("Client ajouté avec succès !")
                    st.rerun()

    if clients:
        st.markdown("---")
        st.markdown('<div class="section-title">Supprimer un client</div>',
                    unsafe_allow_html=True)

        client_options = {
            f"{c.get('nom', 'Client')} — {c.get('email', '')} (ID: {c.get('id')})":
            c.get("id")
            for c in clients
        }

        selected_client = st.selectbox(
            "Choisir un client",
            list(client_options.keys())
        )

        if st.button("Supprimer le client"):
            ok, err = api_delete(
                f"{VENTES_URL}/clients/{client_options[selected_client]}"
            )
            if err:
                show_error(err)
            else:
                st.success("Client supprimé.")
                st.rerun()


# =====================================================
# COMMANDES
# =====================================================

elif page == "Commandes":

    page_header(
        "Gestion des Commandes",
        "Créez et suivez les commandes de votre boutique."
    )

    commandes, error = get_records(
        f"{VENTES_URL}/commandes", "commandes"
    )

    if error:
        show_error(error)
    else:
        st.markdown(
            f'<div class="section-title">Toutes les commandes ({len(commandes)})</div>',
            unsafe_allow_html=True
        )

        if commandes:
            st.dataframe(
                pd.DataFrame(commandes),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Aucune commande enregistrée.")

    st.markdown("---")
    st.markdown('<div class="section-title">Créer une commande</div>',
                unsafe_allow_html=True)

    clients, err_clients = get_records(
        f"{VENTES_URL}/clients", "clients"
    )
    produits, err_produits = get_records(
        f"{CATALOGUE_URL}/produits", "produits"
    )

    if err_clients:
        show_error(err_clients)
    elif err_produits:
        show_error(err_produits)
    elif not clients:
        st.warning("Ajoutez un client avant de créer une commande.")
    elif not produits:
        st.warning("Ajoutez un produit avant de créer une commande.")
    else:
        client_options = {
            f"{c.get('nom', 'Client')} (ID: {c.get('id')})": c.get("id")
            for c in clients
        }

        product_options = {
            f"{p.get('nom', 'Produit')} — {format_money(p.get('prix', 0))}":
            p for p in produits
        }

        with st.form("form_commande"):
            client_label = st.selectbox(
                "Client", list(client_options.keys())
            )
            product_label = st.selectbox(
                "Produit", list(product_options.keys())
            )
            quantite = st.number_input(
                "Quantité", min_value=1, value=1, step=1
            )

            product_selected = product_options[product_label]
            prix_unitaire = float(product_selected.get("prix", 0))
            stock_disponible = int(product_selected.get("stock", 0))

            st.caption(
                f"Prix unitaire : {format_money(prix_unitaire)}"
                f" | Stock disponible : {stock_disponible}"
            )

            st.markdown(
                f"**Total estimé : {format_money(prix_unitaire * quantite)}**"
            )

            submitted = st.form_submit_button(
                "＋ Confirmer la commande", use_container_width=True
            )

            if submitted:
                if int(quantite) > stock_disponible:
                    st.error("Stock insuffisant pour cette commande.")
                else:
                    payload = {
                        "client_id": client_options[client_label],
                        "produit_id": product_selected.get("id"),
                        "quantite": int(quantite)
                    }

                    result, err = api_post(
                        f"{VENTES_URL}/commandes", payload
                    )

                    if err:
                        show_error(err)
                    else:
                        st.success("Commande créée avec succès !")
                        st.rerun()

    if commandes:
        st.markdown("---")
        st.markdown('<div class="section-title">Annuler une commande</div>',
                    unsafe_allow_html=True)

        order_options = {
            f"Commande #{c.get('id')} — {format_money(c.get('total', 0))}":
            c.get("id")
            for c in commandes
        }

        selected_order = st.selectbox(
            "Choisir une commande à annuler",
            list(order_options.keys())
        )

        if st.button("Annuler la commande"):
            ok, err = api_delete(
                f"{VENTES_URL}/commandes/{order_options[selected_order]}"
            )

            if err:
                show_error(err)
            else:
                st.success("Commande annulée et stock restauré.")
                st.rerun()


# =====================================================
# ALERTES DE STOCK
# =====================================================

elif page == "Alertes de Stock":

    page_header(
        "Alertes de Stock",
        "Surveillez les produits dont le stock est faible ou épuisé."
    )

    data, error = api_get(f"{CATALOGUE_URL}/alertes-stock")

    if error:
        show_error(error)
    else:
        data = data if isinstance(data, dict) else {}
        alertes = get_field(data, "alertes", default=[])
        nombre = get_field(data, "nombre_alertes", default=len(alertes))

        c1, c2 = st.columns(2)
        with c1:
            stat_card("⚠️", "ALERTES ACTIVES", nombre)
        with c2:
            ruptures = [
                a for a in alertes
                if a.get("statut") == "Rupture de stock"
            ]
            stat_card("🚨", "RUPTURES DE STOCK", len(ruptures))

        st.markdown('<div class="section-title">État des stocks</div>',
                    unsafe_allow_html=True)

        if alertes:
            for alerte in alertes:
                statut = alerte.get("statut", "Stock faible")
                icon = "🚨" if statut == "Rupture de stock" else "⚠️"

                st.markdown(f"""
                <div class="alert-card">
                    <strong>{icon} {alerte.get('nom', 'Produit')}</strong><br>
                    <span style="color:#927D80;font-size:13px;">
                        Stock actuel : {alerte.get('stock', 0)}
                        &nbsp; | &nbsp;
                        Quantité minimale : {alerte.get('quantite_minimale', 0)}
                    </span><br>
                    <strong style="color:#A65E65;">{statut}</strong>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("Tous les produits ont un stock suffisant. 🌸")

        st.markdown("---")

        if st.button("Actualiser les alertes"):
            st.rerun()


# =====================================================
# FACTURATION PDF
# =====================================================

elif page == "Facturation PDF":

    page_header(
        "Facturation",
        "Générez et téléchargez les factures de vos commandes."
    )

    commandes, error = get_records(
        f"{VENTES_URL}/commandes", "commandes"
    )

    if error:
        show_error(error)
    elif not commandes:
        st.info("Aucune commande disponible pour générer une facture.")
    else:
        st.markdown('<div class="section-title">Générer une facture</div>',
                    unsafe_allow_html=True)

        order_options = {
            f"Commande #{c.get('id')} — {format_money(c.get('total', 0))}":
            c.get("id")
            for c in commandes
        }

        selected_label = st.selectbox(
            "Sélectionner une commande",
            list(order_options.keys())
        )

        selected_id = order_options[selected_label]

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">🧾</div>
            <div class="stat-label">FACTURE SÉLECTIONNÉE</div>
            <div class="stat-value">N° {selected_id}</div>
            <div style="color:#927D80;font-size:12px;">
                ALABOUTIQUE · Facturation client
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        if st.button("Générer la facture PDF", use_container_width=True):
            try:
                response = requests.get(
                    f"{VENTES_URL}/commandes/{selected_id}/facture",
                    timeout=20
                )

                response.raise_for_status()

                st.download_button(
                    label="⬇️ Télécharger la facture",
                    data=response.content,
                    file_name=f"facture_{selected_id}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

                st.success("Facture générée avec succès !")

            except requests.exceptions.RequestException as e:
                st.error(f"Erreur de génération PDF : {e}")


# =====================================================
# HISTORIQUE CLIENTS
# =====================================================

elif page == "Historique Clients":

    page_header(
        "Historique Clients",
        "Consultez les achats et les commandes de chaque client."
    )

    clients, error = get_records(
        f"{VENTES_URL}/clients", "clients"
    )

    if error:
        show_error(error)
    elif not clients:
        st.info("Aucun client enregistré.")
    else:
        client_options = {
            f"{c.get('nom', 'Client')} — {c.get('email', '')}":
            c.get("id")
            for c in clients
        }

        selected_client_label = st.selectbox(
            "Sélectionner un client",
            list(client_options.keys())
        )

        client_id = client_options[selected_client_label]

        historique, error = api_get(
            f"{VENTES_URL}/clients/{client_id}/historique"
        )

        if error:
            show_error(error)
        else:
            historique = historique if isinstance(historique, dict) else {}

            client_info = get_field(
                historique, "client", default={}
            )

            nombre_commandes = get_field(
                historique, "nombre_commandes", default=0
            )

            total_achats = get_field(
                historique, "total_achats", default=0
            )

            achats = get_field(
                historique, "historique", default=[]
            )

            st.markdown('<div class="section-title">Résumé du client</div>',
                        unsafe_allow_html=True)

            c1, c2 = st.columns(2)

            with c1:
                stat_card("🛍️", "NOMBRE DE COMMANDES", nombre_commandes)

            with c2:
                stat_card("💰", "TOTAL DES ACHATS",
                          format_money(total_achats))

            if isinstance(client_info, dict):
                st.markdown(
                    f"**Client :** {client_info.get('nom', '')}"
                    f"  \n**E-mail :** {client_info.get('email', '')}"
                )

            st.markdown('<div class="section-title">Historique des achats</div>',
                        unsafe_allow_html=True)

            if achats:
                st.dataframe(
                    pd.DataFrame(achats),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("Ce client n'a pas encore effectué de commande.")


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    ALABOUTIQUE · ELEGANCE IS AN ATTITUDE · 2026
</div>
""", unsafe_allow_html=True)
