# top-dog — contrôle des frames (avant rendu complet) et du rendu final

Module `top_dog.py`, données `top_dog.csv` (90 années, 1936–2025, AKC). Pitch Rédac `p-mx5wkdkl0`, mode autonome.
Durée : 70,25 s (intro 5 s · 1936→2025 à 1 année = 1 temps de 96 BPM + 1 temps de silence avant 1983 · fin 5 s · outro 4 s). Le retour du cocker (1983) tombe à 35,0 s, au milieu.
Frames regardées : 1,0 · 3,0 · 6,0 · 15,75 (1953) · 21,0 (1961) · 30,0 · 34,6 (pause 1982) · 35,4 (1983) · 40,5 (1991) · 45,0 · 55,0 · 59,6 (2022) · 62,0 (2025) · 64,5 · 67,5 + planche contact du MP4 (1 image / 4 s).

## Chiffres = CSV = sources
- Règnes recalculés depuis le CSV (asserts) : Cocker 1936–1952, Beagle 1953–1959, Poodle 1960–1982, Cocker 1983–1990, Labrador 1991–2021, French Bulldog 2022–2025. Totaux : Cocker 25, Beagle 7, Poodle 23, Lab 31, Frenchie 4 (= 90).
- Sources (≥ 2 par période) : 1936–52 AKC « Top ten breeds of the 1940s » + Stacker (données AKC) ; 1953–59 Stacker + Inquirer 2013 ; 1960–82 Stacker + CS Monitor + Inquirer ; 1983–90 AKC « 1980s » + Stacker ; 1991–2021 AKC « 2000s » (n°1 dès 1991) + Stacker (1991–2019) + communiqué AKC 16/03/2021 (2020 = 30e année) + NPR/CBS 15/03/2023 (règne de 31 ans terminé en 2022) ; 2022–2025 NPR/CBS + AKC « Most popular dog breeds 2025 » + FOX/LiveNOW 21/03/2026 (4e année d'affilée en 2025).
- Note : la page AKC des années 1940 écrit « sixteen years, from 1936 to 1952 » ; l'écran dit seulement « after 17 years » = 1936–1952 inclus (calcul), plages concordantes dans toutes les sources.
- Bannières : « 10 YEARS ON TOP » (1945) ; « COCKER FALLS · AFTER 17 YEARS » (1953) ; « POODLE! » (1960) ; « COCKER GONE 20 YEARS » (1972 = 20e année sans) ; « 1982... 30 YEARS WITHOUT THE COCKER » ; « COCKER IS BACK! 30 YEARS LATER » (1983) ; « LABRADOR TAKES OVER » (1991) ; « LAB: 10/20/30 YEARS » (2000, 2010, 2020) ; « FRENCH BULLDOG! ENDS THE LAB'S 31-YEAR REIGN » (2022) ; « 2025: FRENCH BULLDOG · 4 YEARS IN A ROW » ; « ONLY ONE CAME BACK · COCKER: 1936-52 + 1983-90 » (seul retour depuis 1936 : vrai sur la fenêtre affichée).
- Compteurs : « n YRS » sous chaque chien = années à la 1re place jusqu'à l'année courante ; « REIGN » = année − début + 1 ; « COCKER OFF THE THRONE » = 1953→1982 puis 1991→ (vérifiés sur les frames : 1956 → 4, 1963 → 11, 1982 → 30, 2000 → 10, 2019 → 29).
- Unités : années et comptes seulement (rien à convertir SI/US). HUD : « #1 AKC DOG BREED » ; l'outro précise « purebred registration rankings ».

## Axes, lisibilité
- Frise du bas : 1936 à gauche → 2025 à droite, repère 1983, curseur = année courante, un segment de couleur par règne.
- Corrigé après la 1re passe : étiquettes/compteurs de l'étagère qui chevauchaient le lambrequin du rideau (étagère remontée, scène descendue) ; « NEW #1! » qui tombait sur les pattes du chien (déplacé sur le podium) ; ligne de l'outro « LAB: 31 YEARS IN A ROW » trop large (coupée en 2) ; texte « never came back again » remplacé par un compteur vérifiable.
- Rien de coupé, pas de chevauchement HUD / bannière / étagère / podium / frise ; texte lisible en 540×960. Aucun mot sur l'IA ni sur la fabrication.

## Musique
loop: F–Dm–Bb–C 96 BPM shuffle · 1 année = 1 temps · race → timbre (cocker marimba, beagle cor 8-bit, caniche clavecin, labrador piano électrique, bouledogue accordéon) · donnée → degré dans l'accord · durée du règne → couches (10 ans contre-arpège, 20 ans hats 16e + stabs, 30 ans nappe) · break : 1982 + 1 temps de silence · drop 1 : 1983, la phrase de 8 notes de l'intro revient note pour note (8 ans de 2e règne = 8 temps) · drop 2 : 2025 + arpège.
Vérifié par script : notes de l'intro = 1936–1943 = 1983–1990 (65 69 72 81 74 69 65 69). Tessiture 46–81 (MIDI), pas de glissando. RMS 0,06–0,11, crête 0,89 normalisée, pas de saturation.

## Retouche v2 (2 déc., demande validate-top-dog, portée : musique + visuels seulement)
Remarque de Guillaume : « Le bandeau avec les noms de chiens bloque visuellement les petites animations de pattes de chien. La musique est cool mais pourrait être plus travaillée. »
Identique : données (CSV, 90 années), timing (1 année = 1 temps, 96 BPM, 1983 à 35,0 s, drop 2025 à 61,25 s), durée 70,3 s, scènes, bannières, textes, timbres des 5 races, phrase du cocker (intro = 1936-43 = 1983-90, vérifié par script).
Visuels : le panneau du podium (nom de la race) est raccourci et s'arrête au-dessus du sol ; le sol est agrandi : la piste d'empreintes est entièrement visible (2 rangées, empreinte qui « saute » sur le temps, fondu 4 s). Le badge « NEW #1! » passe à gauche du chien, et n'apparaît qu'une fois le nouveau chien posé (plus jamais sur un chien qui glisse). Frames relues : 3 · 12 · 15,75 · 20,1 · 34,6 · 35,2 · 35,3 · 35,7 · 40,2 · 40,8 · 45 · 59,5 · 62 · 64,5 · 67,5 + planche contact du MP4.
Musique : même boucle et même mélodie de données ; arrangement retravaillé, un groove par règne : cocker = shuffle swing + basse walking + accords « charleston » ; beagle = galop de chasse (hats da-da-DUM, toms) + basse en octaves ; caniche = baroque, croches droites + clavecin Alberti ; labrador = soul (kick/rim serrés, basse syncopée, stabs de piano électrique sur 2 et 4, + les couches 10/20/30 ans) ; bouledogue = musette « oom-pah » (accordéon sur 2 et 4) avec modulation d'un ton (G–Em–C–D) pour la fin. + nappe d'accords sous tout le morceau, fill à la fin de chaque phrase de 4 mesures, roulement de toms avant chaque changement de n°1, nouvelle batterie (kick avec attaque, caisse claire avec corps). Mix : mélodie des races ≥ 33 % de l'énergie dans les passages chargés, -14 LUFS (loudnorm 2 passes), crête -1,5 dBTP, pas d'aigu strident ni de glissando.
Partition Atelier : réexportée depuis le même plan de groove (903 événements, kick/bass/keys/harpsi présents).
