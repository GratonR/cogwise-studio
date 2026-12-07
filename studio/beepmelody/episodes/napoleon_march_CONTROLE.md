# napoleon-march — contrôle avant rendu (2026-12-07)

Sujet choisi par Guillaume en réunion de Rédac (redac_meetings/2026-12-06-1649, point p13), mode autonome.
Titre : « 422,000 men marched on Moscow. Listen to who came back ».

## Données (≥ 2 sources, ligne par ligne)
- **Effectifs : 48 points** = les 48 lignes de `army` du paquet npm `@stdlib/datasets-minard-napoleons-march` (v0.2.3),
  recoupées une à une avec `Minard.troops` du paquet R HistData de Michael Friendly (51 lignes, via Rdatasets) :
  colonne `histdata_row` du CSV. Les 3 lignes en plus de HistData sont des doublons « A puis R » au même endroit
  (Moscou, Polotsk, Riga) : même valeur, pas de note en plus.
- Écarts tranchés (colonne `note`) :
  - colonne nord au départ de Polotsk (lon 28.7, retraite) : `army.csv` de stdlib dit 30 000, `army.json` de stdlib et HistData disent **33 000** → 33 000 ;
  - 8 000 hommes : lon 24.6 dans stdlib, **25.0** dans HistData (et l'étiquette « 8000 » de Minard est à 25.0) → 25.0 (position seulement).
  - après la Bérézina, stdlib range la colonne restante dans le groupe 2, HistData dans le groupe 1 : **mêmes valeurs**
    (20 000, 12 000, 14 000, 8 000, 4 000, 4 000, 4 000). À l'écran : une seule colonne « MAIN ARMY ».
- Chiffres clés vérifiés hors des deux jeux de données :
  - **422 000** au départ = 340 000 + 60 000 + 22 000 (les 3 colonnes au point 1) ; datavis.ca (Friendly, Re-Visions of Minard), masswerk.at, sciencenorway.no, lindahall.org, American University (edspace).
  - **100 000** à Moscou : masswerk.at, sciencenorway.no, lindahall.org.
  - **10 000** revenus = 4 000 + 6 000 (dernier point des 2 colonnes restantes) : masswerk.at, sciencenorway.no, lindahall.org, American University.
  - Sortie de Russie le **14 déc. 1812** : American University (« December 14th »), masswerk.at (« on December 14 »).
- **Températures : 9 points**, stdlib `temperature` = HistData `Minard.temp` (valeurs et longitudes identiques).
  Échelle **Réaumur** (notes stdlib ; lindahall.org, masswerk.at, American University) → °C = °R × 1,25 ; °F = °C × 1,8 + 32.
  Date du 24 nov. : écrite dans stdlib, absente de HistData mais retrouvée par sa colonne `days` (18 oct. +6 +16 +5 +10 = 24 nov.).
  Affichage arrondi à l'entier sauf les .5 exacts : 0 °C·32 °F ; -11 °C·12 °F (-11,25/11,75) ; -26 °C·-15 °F (-26,25/-15,25) ;
  -14 °C·7 °F (-13,75/7,25) ; -25 °C·-13 °F ; -30 °C·-22 °F ; **-37,5 °C·-35,5 °F (-30 °R, 6 déc., le plus froid)** ; -32,5 °C·-26,5 °F.
- L'écran dit « MINARD'S COUNT » et « MODERN HISTORIANS' ESTIMATES DIFFER » (American University cite ~30 000 retours selon des estimations modernes).
- Pas de chiffre affiché qui ne vienne pas d'une ligne : pas de total intermédiaire (on n'affiche le total qu'au départ, 422 000, et à l'arrivée, 10 000).

## Contrôle automatique (script)
- 48/48 lignes : la valeur affichée dans le HUD 0,3 s après le bip = la valeur du CSV (0 écart).
- 9/9 températures : la lecture affichée au moment du passage = le CSV, conversion °C/°F recalculée.
- Asserts dans le module : 422 000 au départ, 10 000 à l'arrivée, 100 000 à Moscou, -30 °R minimum, 38 pas, mesures calées.

## Frames relues (preview puis planche contact du rendu)
1,0 s (accroche) · 3,0 · 6,0 (KOWNO) · 15,2 (Vitebsk) · 27,6 (MOSCOW) · 31,0 (pause, « …AND NOW ») · 33,0 (RETREAT 18 oct.)
· 42,0 (14 nov. -26 °C) · 46,2 (BOBR) · 49,8 (BEREZINA) · 52,5 (6 déc. -37,5 °C) · 60,5 (KOWNO) · 64,0 (10,000) · 70,0 (outro).
- Unités : °C d'abord, °F dessous, Réaumur seulement en petit dans l'outro.
- Lisibilité : bannières dans la bande crème entre le HUD et la scène (plus de chevauchement avec les soldats),
  noms des villes au-dessus des panneaux, légende des 3 colonnes dans le panneau du bas. Rien de coupé.
- Pas de reprise de l'image de Minard (pas de bande de largeur, pas de carte) : colonnes de soldats pixel, 1 soldat = 2 000 hommes.
- Aucun mot sur l'IA ou la fabrication.
- Corrigé après la 1re planche : chiffres par colonne qui recouvraient les soldats (retirés, ils sont dans le HUD),
  bannières déplacées, sol qui redevenait brun quand la température remontait (la neige ne fait plus que s'accumuler),
  flèches non affichées par la police (retirées), dômes de Moscou absents pendant la pause.

## Musique (règle du 23/11)
« boucle : Dm–Bb–Gm–A 92 BPM · 1 point = 1 pas de 2 temps · effectif → degré dans l'accord (gros = aigu) · courbe → densité ·
pause : Moscou · drop : Bérézina · basse = température au retour ».
- (a) motif « DAAA-da » du fifre (note de la donnée + note de passage), joué dès l'intro avec l'armée entière ;
- (b) variation : la même marche, les notes descendent avec l'effectif, les couches tombent (roulements, pad, charleston) ;
- (c) cassure : Moscou, 2 mesures sans batterie, cloches d'église ; 2 temps de silence avant la Bérézina ;
- (d) Bérézina : crash + boum, deux colonnes → une ; fin : les deux dernières notes (4 000 + 6 000) sonnent seules, puis le motif du début revient sur une seule voix.
- Élément propre au sujet : marche militaire (caisse claire, fifre) qui se transforme en battement de cœur + vent au retour ; la basse suit la température.
- Notes de la donnée : MIDI 55 à 81 (G3–A5), pas de glissando, pas d'aigu strident. -14 LUFS.

## Rendu
72,06 s (62–75 ✔), 1080×1920, 30 fps, AAC ; couverture « 422,000 WENT. WHO CAME BACK? » (image à 7,5 s).
