import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_NAME = Path(__file__).with_name("catalogue.db")


# =====================================
# 1. CONNEXION A LA BASE DE DONNEES
# =====================================

def connecter_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# =====================================
# 2. INITIALISATION DE LA BASE
# =====================================

def initialiser_db():
    conn = connecter_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fournisseurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            famille TEXT,
            prix REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            quantite_minimale INTEGER DEFAULT 0,
            depot TEXT,
            fournisseur_id INTEGER NOT NULL,
            FOREIGN KEY (fournisseur_id)
                REFERENCES fournisseurs(id)
        )
    """)

    conn.commit()
    conn.close()

    print("Base de données catalogue prête !")


# =====================================
# 3. AFFICHER LES FOURNISSEURS
# =====================================

@app.route("/fournisseurs", methods=["GET"])
def afficher_fournisseurs():
    conn = connecter_db()

    fournisseurs = conn.execute(
        "SELECT * FROM fournisseurs"
    ).fetchall()

    conn.close()

    return jsonify([dict(f) for f in fournisseurs])


# =====================================
# 4. AJOUTER UN FOURNISSEUR
# =====================================

@app.route("/fournisseurs", methods=["POST"])
def ajouter_fournisseur():
    data = request.get_json()

    if not data or not data.get("nom"):
        return jsonify({"erreur": "Nom obligatoire"}), 400

    conn = connecter_db()

    conn.execute(
        "INSERT INTO fournisseurs (nom) VALUES (?)",
        (data["nom"],)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Fournisseur ajouté avec succès"
    }), 201


# =====================================
# 5. AFFICHER LES PRODUITS
# =====================================

@app.route("/produits", methods=["GET"])
def afficher_produits():
    conn = connecter_db()

    produits = conn.execute("""
        SELECT produits.*, fournisseurs.nom AS fournisseur
        FROM produits
        JOIN fournisseurs
        ON produits.fournisseur_id = fournisseurs.id
    """).fetchall()

    conn.close()

    return jsonify([dict(p) for p in produits])

# =====================================
# 6. AJOUTER UN PRODUIT
# =====================================

@app.route("/produits", methods=["POST"])
def ajouter_produit():
    data = request.get_json()

    champs = ["nom", "prix", "stock", "fournisseur_id"]

    if not data or any(champ not in data for champ in champs):
        return jsonify({"erreur": "Données manquantes"}), 400

    conn = connecter_db()

    fournisseur = conn.execute(
        "SELECT id FROM fournisseurs WHERE id = ?",
        (data["fournisseur_id"],)
    ).fetchone()

    if fournisseur is None:
        conn.close()
        return jsonify({"erreur": "Fournisseur introuvable"}), 404

    conn.execute("""
        INSERT INTO produits
        (nom, famille, prix, stock, quantite_minimale, depot, fournisseur_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data["nom"],
        data.get("famille"),
        data["prix"],
        data["stock"],
        data.get("quantite_minimale", 0),
        data.get("depot"),
        data["fournisseur_id"]
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Produit ajouté avec succès"}), 201


# =====================================
# 7. AFFICHER UN PRODUIT PAR ID
# =====================================

@app.route("/produits/<int:id>", methods=["GET"])
def afficher_produit(id):
    conn = connecter_db()

    produit = conn.execute("""
        SELECT produits.*, fournisseurs.nom AS fournisseur
        FROM produits
        JOIN fournisseurs
        ON produits.fournisseur_id = fournisseurs.id
        WHERE produits.id = ?
    """, (id,)).fetchone()

    conn.close()

    if produit is None:
        return jsonify({"erreur": "Produit introuvable"}), 404

    return jsonify(dict(produit))


# =====================================
# 8. SUPPRIMER UN PRODUIT
# =====================================

@app.route("/produits/<int:id>", methods=["DELETE"])
def supprimer_produit(id):
    conn = connecter_db()

    produit = conn.execute(
        "SELECT id FROM produits WHERE id = ?", (id,)
    ).fetchone()

    if produit is None:
        conn.close()
        return jsonify({"erreur": "Produit introuvable"}), 404

    conn.execute(
        "DELETE FROM produits WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Produit supprimé avec succès"})


# =====================================
# 9. MODIFIER LE STOCK
# =====================================

@app.route("/produits/<int:id>/stock", methods=["PUT"])
def modifier_stock(id):
    data = request.get_json()

    if not data or "quantite" not in data:
        return jsonify({"erreur": "Quantité obligatoire"}), 400

    quantite = data["quantite"]

    if not isinstance(quantite, int) or isinstance(quantite, bool) or quantite == 0:
        return jsonify({"erreur": "Quantité invalide"}), 400

    conn = connecter_db()

    produit = conn.execute(
        "SELECT stock FROM produits WHERE id = ?", (id,)
    ).fetchone()

    if produit is None:
        conn.close()
        return jsonify({"erreur": "Produit introuvable"}), 404

    nouveau_stock = produit["stock"] - quantite

    if nouveau_stock < 0:
        conn.close()
        return jsonify({"erreur": "Stock insuffisant"}), 400

    conn.execute(
        "UPDATE produits SET stock = ? WHERE id = ?",
        (nouveau_stock, id)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Stock mis à jour",
        "nouveau_stock": nouveau_stock
    })
    
    
# =====================================
# 10. ALERTES DE STOCK
# =====================================

@app.route("/alertes-stock", methods=["GET"])
def afficher_alertes_stock():

    conn = connecter_db()

    produits = conn.execute("""
        SELECT id, nom, stock, quantite_minimale
        FROM produits
        WHERE stock <= quantite_minimale
        ORDER BY stock ASC
    """).fetchall()

    conn.close()

    alertes = []

    for produit in produits:

        if produit["stock"] == 0:
            statut = "Rupture de stock"
        else:
            statut = "Stock faible"

        alertes.append({
            "id": produit["id"],
            "nom": produit["nom"],
            "stock": produit["stock"],
            "quantite_minimale": produit["quantite_minimale"],
            "statut": statut
        })

    return jsonify({
        "nombre_alertes": len(alertes),
        "alertes": alertes
    })


# =====================================
# 10. LANCEMENT DU SERVICE
# =====================================

if __name__ == "__main__":
    initialiser_db()
    app.run(port=5001, debug=True)
