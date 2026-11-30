# baby-names — contrôle des frames (étape 3/4, avant rendu complet)

Module `baby_names.py`, données `baby_names.csv` (146 années, 1880–2025). Durée prévue : 71,1 s (intro 3,3 s · 1880→2025 à 1 année = 1 temps de 144 BPM · fin 3,3 s · outro 4 s).
Frames regardées : 1,2 s (intro) · 4,0 (1880) · 22,2 (1924) · 31,6 (1947) · 34,0 (1953) · 36,9 (1960) · 47,5 (1985) · 58,0 (2011) · 64,5 (drop 2025) · 66,5 (plus long règne) · 69,5–70 (outro).

## Chiffres = CSV = sources
- Règnes recalculés depuis le CSV au chargement (asserts) : Mary 1880–1946 (67 d'affilée, 76 au total), John 1880–1923 (44), David 1960 seul, Michael 1961–1998 (38 ; 44 au total), Olivia 2019–2025, Liam 2017–2025. 13 changements filles, 9 garçons.
- Bannières vérifiées : « JOHN FALLS · AFTER 44 YEARS IN A ROW » (1924, Robert) ; « MARY FALLS · AFTER 67 YEARS IN A ROW » (1947, Linda) ; « MARY IS BACK · FOR 9 MORE YEARS » (1953–1961) ; « DAVID! · ONE YEAR ONLY » (1960) ; « MICHAEL IS BACK · FOR 38 YEARS » ; « 7 NEW #1s IN 12 YEARS · 2008 -> 2019 » (2008 Emma, 2009 Isabella, 2011 Sophia, 2013 Noah, 2014 Emma, 2017 Liam, 2019 Olivia) ; « 2025: OLIVIA & LIAM » ; « LONGEST REIGN: MARY · 67 YEARS IN A ROW (1880-1946) ».
- Compteur « REIGN: n YRS » = année courante − début du règne + 1 (1947 Linda : 1 YR ; 2011 Jacob : 13 YRS ; 2025 Olivia 7, Liam 9) : conforme.
- Unités : uniquement des années et des comptes (pas d'unité SI/US à convertir).
- Source à l'écran (outro) : SSA, top names + national names file ; mention que les premières années viennent de demandes de carte de sécurité sociale plus tardives (limite connue des données SSA d'avant 1937).

## Axes, lisibilité
- Frise du bas : 1880 à gauche → 2025 à droite, curseur = année courante ; un segment de couleur par règne, nom écrit seulement s'il tient (MARY, JOHN, MICHAEL).
- Corrigé après la 1re passe : sous-titre de l'intro qui touchait « SINCE 1880 » ; berceaux qui passaient sous « REIGN » et « NEW #1! » (étiquette déplacée au-dessus de la plaque, compteur sur fond clair) ; question de l'outro trop large (coupée en 2 lignes).
- Rien de coupé, pas de chevauchement HUD / bannière / plaques / frise sur les 12 frames. Texte lisible en 540×960.
- Aucun mot sur l'IA ni sur la fabrication.

## Musique (rendu test music.wav, 71,1 s)
Fanfare 8-bit choisie (m2) : D–Bm–G–A, 144 BPM, 1 année = 1 temps ; prénom → degré dans l'accord ; durée du règne → voix plus douce ; nombre de changements sur 15 ans → couches (hats 16e, stabs, contre-arpège) ; break = mesure de 1960 (batterie coupée, David sur la 7e mineure) ; drop 2025 + arpège. Niveaux : RMS 0,09 (intro) → 0,13 (2008–2025), crête 0,89, pas de saturation.

## Retravail r1 (30 nov.) — rythme seul
Remarque de Guillaume : « Pas assez d'infos trop répétitif » → piste choisie r1 « Rythme seul ». Mêmes données (CSV inchangé), mêmes visuels (flux vidéo copié tel quel, frames identiques au contrôle ci-dessus), même durée (71,07 s).
Changé : la musique suit la durée de chaque règne — tous les 10 ans sur le trône, nouveau motif et nouveau rythme pour la voix du couloir ; un roulement + une cloche marquent chaque décennie de règne ; un contre-chant monte d'une note de l'accord par décennie du plus long règne en cours (Mary 1880–1946 = 6 marches) et retombe à chaque couronnement.
Mesure : similarité spectrale des mesures 1884 vs 1900/1916/1932 = 0,99/0,98/0,94 avant → 0,83/0,88/0,80 après (moins de répétition). Niveaux RMS 0,07 → 0,12, crête 0,89, pas de saturation.
