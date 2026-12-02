# france-power-day — contrôle des frames (étape 3/4 co-pilote, 2 déc. 2026)

Musique : Midi, tessiture complète (data_full.json, décision étape 2), rendue avec tools/render_score.js → events.json (146 notes de mélodie, chacune porte l'indice `i` du quart d'heure).
Images lues : 1,5 s · 11,0 s · 31,5 s · 44,0 s · 54,4 s · 73,0 s (540×960), après corrections.

Chiffres affichés = france_power_day.csv (jeudi 26/11/2026, heure locale CET) :
- 03:45 → 51 707,8 MW = « 51.7 GW » (minimum, bannière « 3:45 AM: LOWEST ») ✔
- 04:15 → 51 935,4 MW ✔ · 09:45 → 68 151,8 MW ✔ · 14:30 → 67 973,2 MW ✔ · 21:30 → 63 390,4 MW ✔
- 09:00 → 67 862,4 MW ; « +16.2 GW SINCE 3:45 AM » = 67 862,4 − 51 707,8 = 16 154,6 MW ✔
- 12:30 → 69 121,0 MW (« LUNCH PLATEAU ») ✔ · 16:15 → 65 939,0 MW (« AFTERNOON DIP ») ✔
- 18:45 → 72 026,4 MW = « 72.0 GW » (maximum, note à 53,96 s = note la plus haute) ✔ ; 19:00 = 71 988,1 MW s'affiche aussi « 72.0 GW » (arrondi correct)
- Outro « +39% IN 15 HOURS » = 72 026,4 / 51 707,8 − 1 = 39,3 %, 03:45 → 18:45 = 15 h ✔

Unités : GW / MW (unités SI, identiques aux États-Unis : pas de conversion). Axe du graphe : 50 → 75 GW, le haut = plus grand ; abscisse 0 h → 24 h.
Ciel : lever du soleil à Paris ≈ 8 h 20, coucher ≈ 17 h le 26/11 → soleil dessiné de 8:18 à 17:00, nuit sinon.
Lisibilité : HUD raccourci (« FRANCE · POWER DEMAND », chevauchait la date) ; soleil et lune abaissés/remontés pour ne plus passer sous le panneau ni derrière les immeubles. Rien de coupé, aucun mot sur l'IA.

BLOQUANT avant publication : le pic (72,0 GW à 18:45) n'a qu'UNE source (Energy-Charts, relais RTE/ENTSO-E). RTE éCO2mix inaccessible depuis l'environnement ; recherche web du 2/12 16:20 UTC sans valeur réalisée pour le 26/11. Titre et crédits « RTE » restent provisoires tant que la 2e source manque.
Durée prévue : 75,0 s (fin du dernier temps du morceau à 75,05 s, coupe à 75,0 s avec fondu).

## Variante « carte » (france_power_day_map.py) — demandée par Guillaume, 2 déc. 16:36 UTC
Scène remplacée par la France vue du ciel la nuit : la conso de chaque quart d'heure = l'éclat de la pollution lumineuse
(692 villes GeoNames > 15 000 hab. pondérées par √population + 900 points ruraux, allumés dans l'ordre à mesure que la charge monte ;
intensité ×(0,55 + 0,75 × part de la plage 51,7→72,0 GW)). Contours : Natural Earth 50m (world-atlas 2.0.2). Corse incluse.
Données, musique, HUD, jauge, courbe, bannières et durée (75,0 s) identiques à la version ville (même module importé, seule draw_scene change).
Images lues : 1,5 s · 11,0 s · 31,5 s · 54,4 s · 73,0 s (540×960). Chiffres affichés inchangés (voir plus haut) ✔.
Lisibilité : bannières du haut couvrent le Nord (Lille) pendant ~2,5 s chacune, accepté ; soleil/lune en bas à gauche (mer), ne masque rien.
Stylisation assumée : de jour, les lumières restent dessinées (elles représentent la conso, pas une photo satellite).
BLOQUANT toujours : 2e source du pic (RTE éCO2mix).

## Rendu final version carte (étape 3 bis tranchée : « la carte », 2 déc. 16:42 UTC)
Remarque de Guillaume : « fais gaffe au placement du bandeau qu'il ne cache pas cette douce France ».
Bannières déplacées SOUS la carte (texte y 436, bande libre entre la côte sud y 424 et la courbe y 514, x < 326 pour laisser la Corse) ;
titre d'ouverture réduit (s'arrête à y 122 < haut de la France y 130), sous-titre d'ouverture et récap de fin répartis au-dessus / en dessous de la carte.
Planche contact relue (1 · 6 · 9,5 · 20 · 31 · 42 · 54,1 · 60 · 66 · 71 · 74,5 s) : la France n'est plus jamais masquée, Corse comprise ; chiffres inchangés ✔.
Durée ffprobe : 75,000 s ; musique coupée à 75,0 s avec fondu 1,2 s.
2e source du pic : recherche du 2/12 ~16:50 UTC ; seule trouvée = prévision RTE de la veille (« pointe à 71,5 GW », Bourse Inside 26/11 08:48), cohérente mais pas une valeur réalisée. BLOQUANT maintenu.
