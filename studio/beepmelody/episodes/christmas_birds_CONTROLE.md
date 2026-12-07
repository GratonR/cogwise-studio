# christmas-birds — contrôle avant rendu (2026-12-07)

Sujet : Rédac 2026-12-06-1649, point p11, choisi par Guillaume (mode autonome). Module `christmas_birds.py`, données `christmas_birds.csv`.

## Données (94 comptages, 1921 → 2017 ; pas de données pour 1923, 1927, 1929)
- Source 1 : TidyTuesday 2019-06-18 `bird_counts.csv` (Hamilton CBC, données Bird Studies Canada / Audubon CBC nettoyées par Sharleen W.) :
  espèces = nombre d'espèces avec un compte > 0 ; oiseaux = somme des comptes bruts ; heures = total_hours.
- Source 2 (recoupement) : blog de Sharleen W. « Hamilton CBC part 1 » (ligne brute Audubon 12/26/2016 : 97 espèces, 216,65 h = CSV) ;
  CBC News Hamilton (déc. 2017 : 97e comptage, tradition depuis 1921, le jour de Boxing Day) ; Hamilton City Magazine (déc. 2024 : depuis 1921, le 26 déc.) ;
  rapport Ontbirds du 98e comptage (fondé en 1921 par la Hamilton Bird Protection Society).
- Les « premières apparitions » (étourneau 1924, cardinal 1930, bernache 1960, dindon sauvage 2001) viennent du même jeu de données :
  à l'écran « NEW IN THE COUNT » (nouveau dans ce comptage), pas « arrivée au Canada ». Dindon « on the rise » : CBC News 2017.
- Valeurs vérifiées par assertions dans le module : 1921 = 9 espèces / 32 oiseaux ; 2017 = 100 / 35 946 ; record d'espèces 105 (2011, seul) ;
  record d'oiseaux 106 435 (1981, seul) ; 1936 = 12 163, premier > 10 000 ; 1945 = 33 espèces, plus bas depuis 1928 ;
  1960 = 94, nouveau record (max avant : 78) ; 1997 = 100, première fois (max avant : 98) ; 1985 = 46 830 = 49 % de 1984 (« half ») ;
  2017 / 1981 = -66 % ; heures 8 (1921) → 198,75 (2017) affichées « 8 H → 199 H ».
- Pas d'unités physiques (comptages) ; aucun chiffre arrondi à l'écran sauf 199 h (198,75).

## Frames (t = 1,0 / 3,5 / 6,0 / 7,2 / 14,5 / 26 / 28,8 / 33,5 / 37,8 / 41,3 / 49 / 51,4 / 58,9 / 59,2 / 63 / 66 / 70,8 s + planche finale)
- Chiffres du panneau = CSV pour chaque année vérifiée (17/639 en 1922, 36/12 163 en 1936, 92/106 435 en 1981, 105/69 863 en 2011, 100/35 946 en 2017).
- Graphe : haut = plus d'espèces (repères 50/100), barres = oiseaux (échelle linéaire, max 106 435), légende « BARS = BIRDS ».
- Années manquantes : bandeau « 1923: NO DATA » (et 1927, 1929), un temps muet dans la musique ; rappel dans l'outro.
- Lisibilité : HUD raccourci (le titre ne touche plus l'année), légende du graphe déplacée (ne touche plus « 2017 »), boîte d'intro élargie.
  Rien de coupé, pas de chevauchement HUD/bannière/panneau. Aucun mot sur la fabrication.

## Son
- Boucle G–Em–C–D 100 BPM, swing léger, 1 comptage = 1 temps ; espèces → degré dans l'accord (glockenspiel, 1,5 octave) ;
  oiseaux comptés → arrangement (charley 3 000, grelots + caisse claire 10 000, nappe + célesta 40 000, grelots en doubles 80 000) ;
  espèce nouvelle = petit gazouillis de 2 notes de l'accord ; année sans données = temps muet ; drop : 2011 (105 espèces), arpège ; fin 2017 + 2 mesures.
- Passage le plus chargé (36–44 s) : énergie > 4 kHz 0,3 %, > 2 kHz 0,6 % : pas d'aigu strident ni de glissando. -14 LUFS (loudnorm 2 passes).
- Durée : 71,8 s.
