<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

    <xsl:output method="html" encoding="UTF-8" indent="yes"/>

    <xsl:template match="/">

        <html>
        <head>
            <title>Etat des Stocks</title>
            <style>
                body {
                    font-family: Arial;
                    margin: 30px;
                    background-color: #f5f5f5;
                }

                h1 {
                    text-align: center;
                    color: #333;
                }

                table {
                    width: 100%;
                    border-collapse: collapse;
                    background: white;
                }

                th, td {
                    border: 1px solid #ccc;
                    padding: 10px;
                    text-align: center;
                }

                th {
                    background-color: #333;
                    color: white;
                }

                .alerte {
                    background-color: #f8d7da;
                    color: #721c24;
                }

                .ok {
                    color: #155724;
                    font-weight: bold;
                }
            </style>
        </head>

        <body>

            <h1>État des Stocks du Catalogue Produits</h1>

            <table>
                <tr>
                    <th>Code</th>
                    <th>Famille</th>
                    <th>Désignation</th>
                    <th>Prix Unitaire</th>
                    <th>Stock Actuel</th>
                    <th>Seuil Min</th>
                    <th>Dépôt</th>
                    <th>Statut</th>
                </tr>

                <xsl:for-each select="catalogue/produit">

                    <xsl:sort select="prix_unitaire"
                              data-type="number"
                              order="descending"/>

                    <tr>
                        <xsl:attribute name="class">
                            <xsl:choose>
                                <xsl:when test="quantite_stock &lt;= quantite_minimale">
                                    alerte
                                </xsl:when>
                                <xsl:otherwise>normal</xsl:otherwise>
                            </xsl:choose>
                        </xsl:attribute>

                        <td><xsl:value-of select="@code"/></td>
                        <td><xsl:value-of select="famille"/></td>
                        <td><xsl:value-of select="designation"/></td>

                        <td>
                            <xsl:value-of select="prix_unitaire"/>
                            <xsl:text> </xsl:text>
                            <xsl:value-of select="@devise"/>
                        </td>

                        <td><xsl:value-of select="quantite_stock"/></td>
                        <td><xsl:value-of select="quantite_minimale"/></td>
                        <td><xsl:value-of select="depot"/></td>

                        <td>
                            <xsl:choose>
                                <xsl:when test="quantite_stock &lt;= quantite_minimale">
                                    ALERTE : Réapprovisionner
                                </xsl:when>
                                <xsl:otherwise>
                                    <span class="ok">Stock OK</span>
                                </xsl:otherwise>
                            </xsl:choose>
                        </td>
                    </tr>

                </xsl:for-each>

            </table>

        </body>
        </html>

    </xsl:template>

</xsl:stylesheet>
