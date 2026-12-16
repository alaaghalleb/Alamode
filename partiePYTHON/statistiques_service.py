import sqlite3
from pathlib import Path
from flask import Flask, jsonify

app = Flask(__name__)

CATALOGUE_DB = Path(__file__).with_name("catalogue.db")
VENTES_DB = Path(__file__).with_name("ventes.db")


# =====================================
# CONNEXION AUX BASES DE DONNEES
# =====================================

def connecter_db(chemin):
    conn = sqlite3.connect(chemin)
    conn.row_factory = sqlite3.Row
    return conn


# =====================================
# DASHBOARD ET STATISTIQUES
# =====================================

@app.route("/statistiques", methods=["GET"])
def afficher_statistiques():

    conn_catalogue = connecter_db(CATALOGUE_DB)
    conn_ventes = connecter_db(VENTES_DB)

    # Nombre de produits
    nombre_produits = conn_catalogue.execute(
        "SELECT COUNT(*) FROM produits"
    ).fetchone()[0]

    # Nombre total de fournisseurs
    nombre_fournisseurs = conn_catalogue.execute(
        "SELECT COUNT(*) FROM fournisseurs"
    ).fetchone()[0]

    # Stock total
    stock_total = conn_catalogue.execute(
        "SELECT COALESCE(SUM(stock), 0) FROM produits"
    ).fetchone()[0]

    # Nombre de clients
    nombre_clients = conn_ventes.execute(
        "SELECT COUNT(*) FROM clients"
    ).fetchone()[0]

    # Nombre de commandes
    nombre_commandes = conn_ventes.execute(
        "SELECT COUNT(*) FROM commandes"
    ).fetchone()[0]

    # Chiffre d'affaires
    chiffre_affaires = conn_ventes.execute(
        "SELECT COALESCE(SUM(total), 0) FROM commandes"
    ).fetchone()[0]

    # Produits les plus vendus
    ventes = conn_ventes.execute("""
        SELECT produit_id,
               SUM(quantite) AS quantite_vendue,
               SUM(total) AS montant_total
        FROM commandes
        GROUP BY produit_id
        ORDER BY quantite_vendue DESC
        LIMIT 5
    """).fetchall()

    produits = conn_catalogue.execute(
        "SELECT id, nom FROM produits"
    ).fetchall()

    produits_dict = {
        p["id"]: p["nom"] for p in produits
    }

    top_produits = []

    for vente in ventes:
        top_produits.append({
            "produit": produits_dict.get(
                vente["produit_id"],
                "Produit supprimé"
            ),
            "quantite_vendue": vente["quantite_vendue"],
            "montant_total": round(vente["montant_total"], 2)
        })

    conn_catalogue.close()
    conn_ventes.close()

    return jsonify({
        "nombre_produits": nombre_produits,
        "nombre_fournisseurs": nombre_fournisseurs,
        "stock_total": stock_total,
        "nombre_clients": nombre_clients,
        "nombre_commandes": nombre_commandes,
        "chiffre_affaires": round(chiffre_affaires, 2),
        "top_produits": top_produits
    })


# =====================================
# LANCEMENT DU SERVICE
# =====================================

if __name__ == "__main__":
    app.run(port=5003, debug=True)
