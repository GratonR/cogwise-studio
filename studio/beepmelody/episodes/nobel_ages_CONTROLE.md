# nobel-ages — contrôle des frames (étape 3/4 co-pilote, 7 déc. 2026)

Module `nobel_ages.py` (palette sombre « arcade » par défaut, `NOBEL_PAL=light` = variante claire). Durée prévue : 71,5 s
(intro 3 s + 126 années × 0,5 s + tenue 1,5 s + outro 4 s). Musique : Am–F–C–G 120 BPM · 1 année = 1 temps · âge → degré
dans l'accord (jeune = aigu) · records = accent + arpège + crash · break 1940-1943 (batterie coupée) · drop 2014 → 2019.

Frames vérifiées (`python3 nobel_ages.py at out 1.0 2.8 3.7 4.3 10.5 21.6 23.2 36.0 59.9 60.3 62.6 66.4 68.6 70.6`, + 3 en claire) :
- Chiffres = CSV : Zeeman 37 (phys. 1902), Ross 45 (méd. 1902), Curie 36 (phys. 1903), Bragg 25 (phys. 1915), Fermi 37 (1938),
  Rous 87 (méd. 1966), Hurwicz 90 (éco. 2007), Malala 17 (paix 2014), Penrose 89 (phys. 2020), Goodenough 97 (chim. 2019),
  Hall 83 (éco. 2026, « EST. » : année de naissance seule). Total 1 005 ; par discipline 231/202/235/123/113/101 = 1 005.
- Médiane : 1901-1909 = 58 ans, 2020-2026 = 70 ans (calcul sur le CSV) ; la courbe dorée = médiane glissante sur 9 ans.
- Années sans prix (dateAwarded) : 1914, 1940-1943 → bannière « 1940-1943: NO PRIZES · WORLD WAR II · PAUSE ».
- Axes : x = année 1901 → 2026 (gauche → droite), y = âge 10 → 100 (haut = plus âgé). Unité : années (pas d'équivalent US).
- Lisibilité : bannières « NEW YOUNGEST » en haut du terrain, « NEW OLDEST » en bas, jamais sur le HUD ; textes non coupés
  (outro corrigé : « 1900s 58 / 2020s 70 » sur une ligne lisible ; hauteur des bannières augmentée).
- Aucun mot sur l'IA ou la fabrication.
- 3 âges « to check » vérifiés sur une 2e source (Le Clézio 1940, Agostini 1941, Brunkow 1961) : âges inchangés.
- Son (music.wav provisoire, 73 s) : passage le plus chargé 56-64 s, note de mélodie la plus haute G6 (arpège, carré filtré
  3,8 kHz), pas de glissando ni de sirène.

## Étape 3 refaite (8 déc. 2026) — « Pas des points pas de graphs »
Module `nobel_ages_stage.py` (importe `nobel_ages.py` : mêmes données, même musique, même minutage 71,5 s ; seul le dessin change).
Scène : la scène du Nobel. 1 note = 1 lauréat qui arrive sur scène (personnage pixel, veste couleur de la discipline, âge au-dessus
de la tête ; cheveux gris dès 65 ans, blancs + canne dès 80). Deux piédestaux YOUNGEST / OLDEST avec le détenteur du record en grand,
qui saute au record (projecteur). Sous la scène : âge médian de la décennie en gros chiffre. Plus de nuage de points ni de courbe.
Frames vérifiées (`python3 nobel_ages_stage.py at out 1.0 10.6 23.2 36.2 60.5 63.2 70.6`, + claire 36.2 60.5) :
- Médianes par décennie recalculées sur le CSV (assert 1900s = 58, 2020s = 70) ; 1910s 50, 1960s 57, 2010s 68.
- Piédestaux = score_at() : 25 (Bragg 1915) → 17 (Malala 2014) ; 84 → 85 → 87 (Rous 1966) → 90 → 97 (Goodenough 2019).
- Guerre 1940-1943 : scène vide et assombrie, plaques des piédestaux masquées sous la bannière (plus de texte coupé).
- Une seule couleur de peau neutre pour tous (pas de supposition sur des personnes réelles).

## Étape 3 tranchée (9 déc. 2026) : « Variante claire » → rendu complet
`NOBEL_PAL=light python3 nobel_ages_stage.py` (mur bleu clair, parquet clair). Frames vérifiées avant rendu
(`at out 0.3 1.0 3.7 10.6 23.2 36.2 60.5 63.2 66.0 69.0 70.6`) : piédestaux 37/79 (1902) → 25/84 (1916) → 25/85 (1941, guerre)
→ 25/87 (1967) → 17/90 (2016) → 17/97 (2021, 2026) ; total 1 005, par discipline 231/202/235/123/113/101 ; Hall 83 « EST. » ;
outro HIGH SCORES 17 / 97, médianes 58 → 70. Rien de coupé, aucun mot sur l'IA.
Rendu : 71,53 s (ffprobe), 1080×1920, piste audio ; planche contact relue (frame toutes les 4 s). Couverture à 61 s (« NEW YOUNGEST! Malala »).
