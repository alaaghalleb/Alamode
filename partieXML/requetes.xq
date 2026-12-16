(: ============================================== :)
(: PARTIE 1 : REQUETES XQUERY - MODESTSTYLE       :)
(: ============================================== :)


(: REQUETE 1 : Calculer la valorisation du stock de chaque produit :)

for $p in doc("produit.xml")/catalogue/produit
return
    <valorisation code="{data($p/@code)}">
        {data($p/prix_unitaire) * data($p/quantite_stock)}
    </valorisation>


(: REQUETE 2 : Calculer la quantite totale des produits dans chaque depot :)

for $d in distinct-values(doc("produit.xml")/catalogue/produit/depot)
return
    <depot nom="{$d}">
        {
            sum(
                doc("produit.xml")/catalogue/produit[depot = $d]/quantite_stock
            )
        }
    </depot>


(: REQUETE 3 : Afficher les produits disponibles
   (quantite en stock superieure a zero),
   tries par designation dans l'ordre alphabetique :)

<catalogue_disponible>
{
    for $p in doc("produit.xml")/catalogue/produit
    where $p/quantite_stock > 0
    order by $p/designation ascending
    return
        <produit code="{data($p/@code)}">
            <designation>{data($p/designation)}</designation>
            <prix_unitaire>{data($p/prix_unitaire)}</prix_unitaire>
            <quantite_stock>{data($p/quantite_stock)}</quantite_stock>
        </produit>
}
</catalogue_disponible>
