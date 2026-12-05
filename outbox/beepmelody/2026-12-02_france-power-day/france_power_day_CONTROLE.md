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

## r7 — étape 3/4 visuels « 3 couloirs » (france_power_day_relay.py), 2 déc. ~21:50 UTC
Décision r6 (decide_toi) : A « Midi » 128 BPM (france_power_day_r6_music.py, humeur A, inchangé), coupé à 74,2 s (morceau 75,23 s) avec fondu 0,8 s.
Scène : 3 colonnes lumineuses (nucléaire violet / solaire orange / gaz + barrages corail), hauteur = GW, icône en haut (tour de refroidissement, soleil dont la taille suit les GW, flamme + goutte) ; ciel à l'heure réelle (lever ~8:20, coucher ~17:00) ; flash + anneau à chaque note du couloir ; trait doré = maximum atteint.
Axe coupé : 0–12 GW puis 40–50 GW, MÊME échelle (7 px art / GW) des deux côtés, coupure signalée par « ≈ » sur l'axe et sur la colonne nucléaire.
Petit repère : courbe de la conso dans le HUD (50–74 GW), point = quart d'heure en cours.
Images lues (540×960) : 1,2 · 2,6 · 9,9 · 10,5 · 28,0 · 40,5 · 52,5 · 57,6 · 66,0 · 73,0 s.
Chiffres affichés = france_power_day_mix.csv :
- 02:00 conso 56,0 (55 953) · nucléaire 44,7 (44 695) · gaz+barrages 5,2 (5 221) ✔
- 08:30 67,2 (67 238) · 45,2 · solaire 0,6 (638) · 8,6 (8 628) ✔
- bannière « NUCLEAR = A FLAT LINE · 44.3 TO 45.6 GW » = min 44 312 (01:15) / max 45 643 (23:45) ✔
- « SOLAR PEAK 6.8 GW AT 12:45 » = 6 756 ✔ · « SUNSET » à 17:00 (solaire 0,5) ✔
- « PEAK! DEMAND 72.0 GW · GAS+HYDRO 10.6 GW » à 18:45 = 72 026 / 10 584 ✔ (max des deux séries au même quart d'heure)
- Outro : nucléaire « 45 GW, FLAT ALL DAY », gaz+barrages 10,6 à 18:45, solaire 0,2 GW à 18:45 (192 MW, valeur Energy-Charts après le coucher : probablement estimée) ✔
Unités : GW (SI, identique aux États-Unis, pas de conversion). Haut = plus grand. Rien de coupé ; bannières dans la partie vide en haut à droite (au-dessus des couloirs solaire/gaz), ne couvrent plus la colonne nucléaire (corrigé après la 1re planche). Aucun mot sur l'IA.
Corrigé en cours : « ~0 GW » (tilde mal dessiné par la police) → valeur réelle « 0.2 GW » ; panneau d'outro élargi (le « 5 » de « 50 GW » dépassait).
TOUJOURS OUVERT : 2e source au quart d'heure (RTE éCO2mix inaccessible ; recherche web du 2/12 21:45 UTC sans valeurs réalisées). À trancher avant la validation : afficher « EST. » / garder une seule source citée.

## Étape 4 — rendu final « 3 couloirs » (r7 tranchée « Ça me va », 3 déc. 06:47 UTC)
Défaut appliqué (rien de contraire dans la réponse) : une seule source citée (Energy-Charts / Fraunhofer ISE, relais ENTSO-E / RTE) et « EST. » sur le solaire du soir :
- légende du bas : « 0.2 EST. » au lieu de « 0.2 GW » quand l'heure ≥ 17:15 et solaire > 0,05 GW (« 0.2 GW EST. » touchait « 45.4 GW », raccourci) ;
- outro : « EST. AT 18:45 (6.8 AT 12:45) ».
Frames relues : 1,2 · 51,0 · 54,0 · 56,6 · 57,6 · 66,0 · 72,5 · 73,0 s, puis planche contact (1 image / 4 s) : chiffres inchangés = france_power_day_mix.csv, rien de coupé, bannières hors des colonnes.
Musique : Midi (humeur A) rendue 74,2 s, loudnorm 2 passes → -13,9 LUFS intégrés.
ffprobe : 74,25 s (couverture 1/30 s comprise), 1080×1920, audio AAC. Couverture à 56,6 s (pic 18:45, 72,0 GW).
Partition Atelier : score.json, 1 436 événements (kick 149, bass 298, snare, hat, keys, lead, mallet, bell).

## Retouche « visuels seuls » (5 déc. 2026) — france_power_day_grid.py
Remarque de Guillaume sur la v2 : « C'est pas beau, et pas assez de mouvement, change complètement le visuel ».
- Nouvelle scène « THE GRID » : nucléaire / solaire / gaz + barrages au sol, l'énergie monte en particules lumineuses
  le long des lignes haute tension jusqu'à une ville dont les fenêtres s'allument avec la demande ; soleil, lune, nuages,
  vapeur, cascade du barrage, TGV, caméra qui dérive + rebond sur le kick + poussée sur le pic, lueur (bloom) la nuit.
- Densité des particules = GW réels, même quantum pour les trois sources (1 particule = 1,5 GW·s) : 2 340 nucléaire,
  384 gaz+barrages, 67 solaire sur la vidéo. Fenêtres allumées = demande 51,7 -> 72,0 GW. Paquets de note solaire/gaz
  à la taille de la valeur (le solaire résiduel du soir reste minuscule).
- Inchangé : données (france_power_day_mix.csv), musique (music.wav identique, « Midi »), timeline (importée de
  france_power_day_relay.py), textes à l'écran (titre, bannières, « EST. » sur le solaire du soir, outro, source).
- Contrôle : frames 0,6 / 2,8 / 12 / 30 / 40,5 / 50 / 55,5–58,5 / 66 / 73 s + planche contact tous les 4 s.
  HUD = CSV (18:45 = 72,0 GW, solaire 6,7–6,8 GW autour de 12:45, nucléaire 44,3–45,6 GW, gaz+barrages max 10,6 GW).
  La caméra ne bouge que la scène : HUD, bannières et légende jamais rognés. Soleil sous la bannière, rien de coupé.
- Durée 74,2 s (ffprobe), 1080×1920, piste audio présente.
