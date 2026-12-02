# us-roads — contrôle des frames (étape 3/4 co-pilote, 2 déc. 2026)

Module `us_roads.py` (visuel + horloge ; musique à l'étape 4). 96 BPM, 1 année = 1 temps, 1921 → 2025 = 105 notes.
Durée prévue : 73,0 s (intro 1 mesure 2,5 s · années 65,6 s · fin de 2025 1 mesure · outro 3 s) → dans 62–75 s, tempo inchangé.

Frames relues (python3 us_roads.py at …) : 0,8 · 2,6 (1921) · 13,4 (1938) · 32,6 (1969) · 35,8 (1974) · 44,6 (1988) · 60,9 (2014) · 64,7 (2020) · 68,0 (2025) · 72,2 (outro).

Chiffres = CSV = sources (NHTSA CDAN 1899-2024 + FHWA FI-200 ; 2025 = estimation NHTSA, affichée « EST. ») :
- 1921 : 24,08 / 100 M mi → 1 mort tous les 4,15 M mi = 6,7 M km ; 13 253 morts ✔
- 1938 : 11,46 ≤ 24,08/2 → « HALF THE 1921 RATE » ✔ ; 1957 : 5,71 ≤ 6,02 → « 4X SAFER » ✔ ; 1988 : 2,32 ≤ 2,41 → « 10X SAFER » ✔
- 1943 : 10,07 → 10,92 (hausse) ✔ ; 1972 : 54 589 morts = maximum de la série ✔
- 1974 : 4,12 → 3,53 = −14 % (pas « la plus forte baisse » : 1938 −18 %, 1924 −16 % ; corrigé) ✔
- 2014 : 1,08 = minimum annuel → 92,6 M mi = 149 M km ✔ ; 2020 : 1,11 → 1,34 = +21 %, kilométrage 3 262 → 2 904 Md mi ✔
- 2024 : 1,19 → 84 M mi = 135 M km ; 39 254 morts ✔ ; 2025 (est.) : 1,10 → 24,08/1,10 = 21,9 ≈ « 22X SAFER » ✔
- Jalons (us_roads_milestones.csv) : ceintures 1968, NHTSA 1970, 55 mph 1974, 1re loi ceinture NY + âge 21 ans 1984, airbags 1998, ESC 2012 ✔

Unités : SI d'abord (« 6.7 MILLION KM »), puis US (« 4.2 MILLION MILES ») ; graphe « DEATHS PER 161 M KM · 100 M MI (LOG) ».
Axes : graphe log, le haut = plus de morts par mile ; repères 1972 (pic des morts) et 2014 (record bas).
Lisibilité : bannière 2025 raccourcie (« 22X SAFER », débordait), étiquette 2014 décalée à gauche de 2025, compteur agrandi
(la ligne « DEATHS IN » touchait le bord), voiture ×2 et route plus haute (ciel vide). Rien de coupé hors panneaux qui sortent de l'écran.
Aucun mot sur l'IA ou la fabrication. Les voitures changent par époque (1921, 1946, 1965, 1990) sans nom de modèle.

## Étape 4 (rendu final, 2 déc. 2026) — palette « coucher de soleil » (choix de Guillaume, carte decision-us-roads-3)
Rendu avec `ROADS_PAL=sunset`. Frames relues : 0,8 · 2,6 · 13,4 · 35,8 · 60,9 · 64,7 · 68,0 · 72,2 — mêmes textes et chiffres
qu'à l'étape 3 ; recalcul : 1938 11,46 → 8,7 M mi = 14,0 M km ✔ · 1974 3,53 → 28,3 M mi = 45,6 M km ✔ · 2014 1,08 → 92,6 M mi = 149 M km ✔ ·
2020 1,34 → 74,6 M mi = 120 M km ✔ · 2025 (est.) 1,10 → 90,9 M mi = 146 M km ✔. Lisible sur ciel orangé (panneaux crème), rien de coupé.
Musique `us_roads_audio.py` : boucle F–C–Dm–Bb 96 BPM · donnée → degré dans l'accord (log du taux + motif de 2 mesures, 1,5 octave) ·
courbe → arrangement (basse marchante 1946, caisse claire 1970, double charleston 1995) · cassures 1943 et 2020 (le taux remonte) : batterie coupée,
seconde bémol · drop : 2014 record bas = crash + arpège sur 2 octaves (montée 2 mesures avant). Notes hors gamme = seulement les 2 cassures voulues ;
note la plus aiguë = Bb6 (écho d'arpège), pas de glissando. Son : loudnorm 2 passes, -14 LUFS.

## RETRAVAIL r1 · étape 3 visuels (2 déc. 2026, ~19:40 UTC) — musique « Moteur » 100 BPM choisie par Guillaume
Horloge à 100 BPM : intro 2,4 s · 1921 → 2025 = 105 temps · fin 1 mesure · outro 3 s = **70,2 s** (dans 62–75 s, rien retiré).
Changé : 6 voitures bien distinctes (1921 tourer, 1946 berline à ailerons, 1964 muscle car, 1980 berline carrée, 1997 SUV, 2015 électrique),
la nouvelle pousse l'ancienne hors de l'écran + étiquette d'époque (cosmétique, aucun modèle ni marque) ; jalons = lignes-étalons colorées
sur le graphe (HWYS 1956, BELTS 1968, NHTSA 1970, 55 MPH 1974, BELT LAW 1984, AIRBAGS 1998, ESC 2012), étiquettes sur 4 rangées
sans chevauchement ; bandeaux de jalons dans un 2e emplacement (plus de collision avec 1957/1972) ; rangée de badges supprimée (redondante).
Nouveau jalon 1956 : Federal-Aid Highway Act, 41 000 mi (66 000 km) d'Interstates prévus — FHWA (history_eisenhower_interstate_system)
+ National Archives (milestone documents) ; 2e source ajoutée pour 1970 (NHTSA), 1974 (TRB SR 204), 2012 (NHTSA FMVSS).
Frames relues : 1,0 · 17,65 (1946, changement) · 23,7 (1956) · 28,4 (1964) · 33,3 (1972) · 41,0 (1985) · 48,2 (1997) · 58,5 (2014) ·
59,05 (2015) · 62,2 (2020) · 65,0 (2025) · 68,5 (outro). Chiffres du compteur inchangés (mêmes données). Outro : panneau allongé (l'étiquette
d'époque dépassait). Variante « dusk » (crépuscule violet, plus grave) prête : ROADS_PAL=dusk.
Musique us_roads_audio.py réécrite (Em–C–Am–B, basse moteur en doubles-croches dès 1946, claps dès 1970, coupure d'un temps avant chaque grosse baisse puis crash).

## RETRAVAIL r1 · étape 4 rendu final (2 déc. 2026, ~21:55 UTC) — « Ça me va (coucher de soleil) » (decision-us-roads-r2)
Rendu `ROADS_PAL=sunset`, 1080×1920, 30 i/s, ffprobe 70,25 s (dans 62–75 s, tempo 100 BPM inchangé).
Planche contact relue sur le MP4 final : 1,0 · 17,65 · 23,7 · 28,4 · 33,3 · 41,0 · 48,2 · 58,5 · 59,05 · 62,2 · 65,0 · 68,5.
Recalcul compteur = CSV : 1946 9,35 → 10,7 M mi = 17,2 M km ✔ · 1956 6,05 → 16,5 / 26,6 ✔ · 1964 5,39 → 18,6 / 29,9 ✔ · 1972 4,33 → 23,1 / 37,2, 54 589 morts ✔ ·
1985 2,47 → 40,5 / 65,2 ✔ · 1997 1,65 → 60,6 / 97,5 ✔ · 2014 1,08 → 92,6 / 149 ✔ · 2015 1,15 → 87,0 / 140 ✔ · 2020 1,34 → 74,6 / 120 ✔ · 2025 (est.) 1,10 → 90,9 / 146 ✔.
Étalons sur le graphe lisibles, étiquettes sans chevauchement, rien de coupé. Son : limiteur crête + gain, -14,0 LUFS, -1,5 dBTP.
Couverture : image 1921 (« IN 1921, EVERY 4 MILLION MILES KILLED SOMEONE ») + titre « 1921: one death every 4 million miles ».
