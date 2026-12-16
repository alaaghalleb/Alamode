from lxml import etree

tree = etree.parse("produit.xml")

# Q1
print("Q1:", tree.xpath("/catalogue/produit/designation/text()"))

# Q2
print("Q2:", tree.xpath("/catalogue/produit[famille='Informatique']"))

# Q3
print("Q3:", tree.xpath("/catalogue/produit[prix_unitaire > 100]/designation/text()"))

# Q4
print("Q4:", [
    p.findtext("designation")
    for p in tree.xpath(
        "/catalogue/produit[quantite_stock <= quantite_minimale]"
    )
])

# Q5
print("Q5:", tree.xpath("/catalogue/produit[depot='Dépôt Central']/@code"))

# Q6
print("Q6:", tree.xpath("count(/catalogue/produit)"))
