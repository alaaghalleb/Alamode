import sqlite3
import requests
from pathlib import Path
from io import BytesIO
from datetime import datetime
from html import escape

from flask import Flask, jsonify, request, send_file

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

app = Flask(__name__)

DB_NAME = Path(__file__).with_name("ventes.db")
CATALOGUE_URL = "http://127.0.0.1:5001"


# =====================================
# 1. CONNEXION DATABASE
# =====================================

def connecter_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# =====================================
# 2. INITIALISATION DATABASE
# =====================================

def initialiser_db():

    conn = connecter_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS commandes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            produit_id INTEGER NOT NULL,
            quantite INTEGER NOT NULL,
            total REAL NOT NULL,
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    """)

    conn.commit()
    conn.close()

    print("Base de données ventes prête !")


# =====================================
# 3. AFFICHER LES CLIENTS
# =====================================

@app.route("/clients", methods=["GET"])
def afficher_clients():

    conn = connecter_db()

    clients = conn.execute(
        "SELECT * FROM clients ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(c) for c in clients])


# =====================================
# 4. AJOUTER UN CLIENT
# =====================================

@app.route("/clients", methods=["POST"])
def ajouter_client():

    data = request.get_json()

    if not data or not data.get("nom") or not data.get("email"):
        return jsonify({"erreur": "Nom et email obligatoires"}), 400

    conn = connecter_db()

    conn.execute("""
        INSERT INTO clients (nom, email)
        VALUES (?, ?)
    """, (
        data["nom"].strip(),
        data["email"].strip()
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Client ajouté avec succès"
    }), 201


# =====================================
# 5. SUPPRIMER UN CLIENT
# =====================================

@app.route("/clients/<int:id>", methods=["DELETE"])
def supprimer_client(id):

    conn = connecter_db()

    client = conn.execute(
        "SELECT id FROM clients WHERE id = ?",
        (id,)
    ).fetchone()

    if client is None:
        conn.close()
        return jsonify({"erreur": "Client introuvable"}), 404

    commandes = conn.execute(
        "SELECT COUNT(*) FROM commandes WHERE client_id = ?",
        (id,)
    ).fetchone()[0]

    if commandes > 0:
        conn.close()
        return jsonify({
            "erreur": "Impossible de supprimer ce client car il possède des commandes"
        }), 400

    conn.execute(
        "DELETE FROM clients WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Client supprimé avec succès"})


# =====================================
# 6. AFFICHER LES COMMANDES
# =====================================

@app.route("/commandes", methods=["GET"])
def afficher_commandes():

    conn = connecter_db()

    commandes = conn.execute("""
        SELECT commandes.*, clients.nom AS client
        FROM commandes
        JOIN clients ON commandes.client_id = clients.id
        ORDER BY commandes.id DESC
    """).fetchall()

    conn.close()

    return jsonify([dict(c) for c in commandes])


# =====================================
# 7. CREER UNE COMMANDE
# =====================================

@app.route("/commandes", methods=["POST"])
def ajouter_commande():

    data = request.get_json()

    champs = ["client_id", "produit_id", "quantite"]

    if not data or any(champ not in data for champ in champs):
        return jsonify({"erreur": "Données manquantes"}), 400

    try:
        client_id = int(data["client_id"])
        produit_id = int(data["produit_id"])
        quantite = int(data["quantite"])
    except (ValueError, TypeError):
        return jsonify({"erreur": "Données invalides"}), 400

    if quantite <= 0:
        return jsonify({"erreur": "Quantité invalide"}), 400

    conn = connecter_db()

    client = conn.execute(
        "SELECT id FROM clients WHERE id = ?",
        (client_id,)
    ).fetchone()

    if client is None:
        conn.close()
        return jsonify({"erreur": "Client introuvable"}), 404

    try:
        response = requests.get(
            f"{CATALOGUE_URL}/produits/{produit_id}",
            timeout=5
        )
        response.raise_for_status()
        produit = response.json()

    except requests.exceptions.RequestException:
        conn.close()
        return jsonify({
            "erreur": "Service catalogue indisponible"
        }), 503

    if produit["stock"] < quantite:
        conn.close()
        return jsonify({"erreur": "Stock insuffisant"}), 400

    total = produit["prix"] * quantite

    try:
        response = requests.put(
            f"{CATALOGUE_URL}/produits/{produit_id}/stock",
            json={"quantite": quantite},
            timeout=5
        )
        response.raise_for_status()

    except requests.exceptions.RequestException:
        conn.close()
        return jsonify({
            "erreur": "Impossible de modifier le stock"
        }), 503

    conn.execute("""
        INSERT INTO commandes
        (client_id, produit_id, quantite, total)
        VALUES (?, ?, ?, ?)
    """, (
        client_id,
        produit_id,
        quantite,
        total
    ))

    commande_id = conn.execute(
        "SELECT last_insert_rowid()"
    ).fetchone()[0]

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Commande créée avec succès",
        "commande_id": commande_id,
        "total": round(total, 2)
    }), 201


# =====================================
# 8. ANNULER UNE COMMANDE
# =====================================

@app.route("/commandes/<int:id>", methods=["DELETE"])
def supprimer_commande(id):

    conn = connecter_db()

    commande = conn.execute(
        "SELECT * FROM commandes WHERE id = ?",
        (id,)
    ).fetchone()

    if commande is None:
        conn.close()
        return jsonify({"erreur": "Commande introuvable"}), 404

    try:
        response = requests.put(
            f"{CATALOGUE_URL}/produits/{commande['produit_id']}/stock",
            json={"quantite": -commande["quantite"]},
            timeout=5
        )
        response.raise_for_status()

    except requests.exceptions.RequestException:
        conn.close()
        return jsonify({
            "erreur": "Impossible de restaurer le stock"
        }), 503

    conn.execute(
        "DELETE FROM commandes WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Commande annulée et stock restauré"
    })


# =====================================
# 9. HISTORIQUE DES CLIENTS
# =====================================

@app.route("/clients/<int:id>/historique", methods=["GET"])
def historique_client(id):

    conn = connecter_db()

    client = conn.execute(
        "SELECT * FROM clients WHERE id = ?",
        (id,)
    ).fetchone()

    if client is None:
        conn.close()
        return jsonify({"erreur": "Client introuvable"}), 404

    commandes = conn.execute("""
        SELECT *
        FROM commandes
        WHERE client_id = ?
        ORDER BY id DESC
    """, (id,)).fetchall()

    conn.close()

    historique = []

    for commande in commandes:

        try:
            response = requests.get(
                f"{CATALOGUE_URL}/produits/{commande['produit_id']}",
                timeout=5
            )

            if response.ok:
                produit = response.json()
                nom_produit = produit["nom"]
            else:
                nom_produit = f"Produit #{commande['produit_id']}"

        except requests.exceptions.RequestException:
            nom_produit = f"Produit #{commande['produit_id']}"

        historique.append({
            "commande_id": commande["id"],
            "produit": nom_produit,
            "quantite": commande["quantite"],
            "total": commande["total"]
        })

    total_achats = sum(c["total"] for c in commandes)

    return jsonify({
        "client": dict(client),
        "nombre_commandes": len(commandes),
        "total_achats": round(total_achats, 2),
        "historique": historique
    })



# =====================================
# 10. FACTURATION PDF - DESIGN PREMIUM
# =====================================

@app.route("/commandes/<int:id>/facture", methods=["GET"])
def generer_facture(id):

    conn = connecter_db()

    commande = conn.execute("""
        SELECT commandes.*, clients.nom AS client_nom,
               clients.email AS client_email
        FROM commandes
        JOIN clients ON commandes.client_id = clients.id
        WHERE commandes.id = ?
    """, (id,)).fetchone()

    conn.close()

    if commande is None:
        return jsonify({"erreur": "Commande introuvable"}), 404

    # Récupération du produit
    try:
        response = requests.get(
            f"{CATALOGUE_URL}/produits/{commande['produit_id']}",
            timeout=5
        )
        response.raise_for_status()
        produit = response.json()
        nom_produit = produit["nom"]
    except requests.exceptions.RequestException:
        nom_produit = f"Produit #{commande['produit_id']}"

    # Couleurs ALABOUTIQUE
    BORDEAUX = colors.HexColor("#713B46")
    ROSE = colors.HexColor("#B9828D")
    ROSE_CLAIR = colors.HexColor("#F1DFE1")
    CREME = colors.HexColor("#FBF7F4")
    TEXTE = colors.HexColor("#35252A")
    GRIS = colors.HexColor("#927D80")
    BLANC = colors.white
    BORDURE = colors.HexColor("#EDE2DF")

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=65
    )

    styles = getSampleStyleSheet()

    # Styles personnalisés
    style_logo = ParagraphStyle(
        "Logo",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=27,
        leading=32,
        textColor=BORDEAUX,
        alignment=0
    )

    style_slogan = ParagraphStyle(
        "Slogan",
        parent=styles["Normal"],
        fontSize=9,
        textColor=GRIS,
        leading=13
    )

    style_facture = ParagraphStyle(
        "Facture",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=28,
        textColor=BORDEAUX,
        alignment=2
    )

    style_normal = ParagraphStyle(
        "NormalPremium",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=16,
        textColor=TEXTE
    )

    style_section = ParagraphStyle(
        "Section",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=BORDEAUX
    )

    style_total = ParagraphStyle(
        "Total",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=18,
        textColor=BLANC,
        alignment=2
    )

    style_total_label = ParagraphStyle(
        "TotalLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=18,
        textColor=BLANC
    )

    style_thanks = ParagraphStyle(
        "Thanks",
        parent=styles["Normal"],
        fontSize=12,
        leading=18,
        textColor=BORDEAUX,
        alignment=1
    )

    elements = []

    # ---------------------------------
    # HEADER
    # ---------------------------------

    logo = [
        Paragraph("ALABOUTIQUE", style_logo),
        Paragraph("BEAUTY IN EVERY DETAIL", style_slogan)
    ]

    titre_facture = [
        Paragraph("FACTURE", style_facture),
        Paragraph(
            f"<font color='#927D80'>N° AB-{commande['id']:04d}</font>",
            style_slogan
        )
    ]

    header = Table(
        [[logo, titre_facture]],
        colWidths=[290, 215]
    )

    header.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
        ("LINEBELOW", (0, 0), (-1, -1), 1.5, ROSE)
    ]))

    elements.append(header)
    elements.append(Spacer(1, 25))

    # ---------------------------------
    # DATE ET INFORMATIONS FACTURE
    # ---------------------------------

    date_facture = datetime.now().strftime("%d/%m/%Y à %H:%M")

    infos_facture = [
        [
            Paragraph(
                "<font color='#927D80'>DATE D'ÉMISSION</font><br/>"
                f"<b>{date_facture}</b>",
                style_normal
            ),
            Paragraph(
                "<font color='#927D80'>RÉFÉRENCE COMMANDE</font><br/>"
                f"<b>CMD-{commande['id']:04d}</b>",
                style_normal
            )
        ]
    ]

    tableau_infos = Table(
        infos_facture,
        colWidths=[252.5, 252.5]
    )

    tableau_infos.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREME),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDURE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 13),
        ("RIGHTPADDING", (0, 0), (-1, -1), 13),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LINEBEFORE", (1, 0), (1, 0), 0.7, BORDURE)
    ]))

    elements.append(tableau_infos)
    elements.append(Spacer(1, 25))

    # ---------------------------------
    # INFORMATIONS CLIENT
    # ---------------------------------

    elements.append(
        Paragraph("INFORMATIONS CLIENT", style_section)
    )
    elements.append(Spacer(1, 10))

    client_nom = escape(str(commande["client_nom"]))
    client_email = escape(str(commande["client_email"]))

    contenu_client = [
        [
            Paragraph(
                f"<b>{client_nom}</b><br/>"
                f"<font color='#927D80'>{client_email}</font>",
                style_normal
            )
        ]
    ]

    carte_client = Table(
        contenu_client,
        colWidths=[505]
    )

    carte_client.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ROSE_CLAIR),
        ("BOX", (0, 0), (-1, -1), 0.7, ROSE),
        ("LINEBEFORE", (0, 0), (0, 0), 4, BORDEAUX),
        ("LEFTPADDING", (0, 0), (-1, -1), 15),
        ("RIGHTPADDING", (0, 0), (-1, -1), 15),
        ("TOPPADDING", (0, 0), (-1, -1), 13),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 13)
    ]))

    elements.append(carte_client)
    elements.append(Spacer(1, 30))

    # ---------------------------------
    # DETAILS DE LA COMMANDE
    # ---------------------------------

    elements.append(
        Paragraph("DÉTAILS DE LA COMMANDE", style_section)
    )
    elements.append(Spacer(1, 12))

    quantite = commande["quantite"]
    total = float(commande["total"])
    prix_unitaire = total / quantite if quantite else 0

    nom_produit = escape(str(nom_produit))

    style_produit = ParagraphStyle(
        "Produit",
        parent=style_normal,
        fontName="Helvetica-Bold",
        fontSize=9
    )

    donnees = [
        [
            "PRODUIT",
            "PRIX UNIT.",
            "QUANTITÉ",
            "TOTAL"
        ],
        [
            Paragraph(nom_produit, style_produit),
            f"{prix_unitaire:.2f} DT",
            str(quantite),
            f"{total:.2f} DT"
        ]
    ]

    tableau = Table(
        donnees,
        colWidths=[195, 105, 90, 115],
        repeatRows=1
    )

    tableau.setStyle(TableStyle([
        # En-tête
        ("BACKGROUND", (0, 0), (-1, 0), BORDEAUX),
        ("TEXTCOLOR", (0, 0), (-1, 0), BLANC),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),

        # Corps du tableau
        ("BACKGROUND", (0, 1), (-1, -1), CREME),
        ("TEXTCOLOR", (0, 1), (-1, -1), TEXTE),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),

        # Bordures et alignement
        ("GRID", (0, 0), (-1, -1), 0.5, BORDURE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),

        # Espacement
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14)
    ]))

    elements.append(tableau)
    elements.append(Spacer(1, 20))

    # ---------------------------------
    # TOTAL A PAYER
    # ---------------------------------

    tableau_total = Table(
        [[
            Paragraph("TOTAL À PAYER", style_total_label),
            Paragraph(f"{total:.2f} DT", style_total)
        ]],
        colWidths=[300, 205]
    )

    tableau_total.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BORDEAUX),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 15),
        ("RIGHTPADDING", (0, 0), (-1, -1), 15),
        ("TOPPADDING", (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 16)
    ]))

    elements.append(tableau_total)
    elements.append(Spacer(1, 35))

    # ---------------------------------
    # MESSAGE DE REMERCIEMENT
    # ---------------------------------

    elements.append(
        Paragraph(
            "<b>Merci pour votre confiance !</b><br/>"
            "<font size='9' color='#927D80'>"
            "Nous sommes ravis de vous compter parmi nos clients."
            "</font>",
            style_thanks
        )
    )

    # ---------------------------------
    # FOOTER
    # ---------------------------------

    def dessiner_footer(canvas, doc):

        canvas.saveState()

        largeur, hauteur = A4

        canvas.setStrokeColor(BORDURE)
        canvas.setLineWidth(0.8)
        canvas.line(45, 48, largeur - 45, 48)

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GRIS)

        canvas.drawString(
            45,
            33,
            "ALABOUTIQUE | Beauty in every detail"
        )

        canvas.drawRightString(
            largeur - 45,
            33,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # Génération du PDF
    document.build(
        elements,
        onFirstPage=dessiner_footer,
        onLaterPages=dessiner_footer
    )

    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"facture_ALABOUTIQUE_{id}.pdf"
    )



# =====================================
# 11. LANCEMENT DU SERVICE
# =====================================

if __name__ == "__main__":
    initialiser_db()
    app.run(port=5002, debug=True)
