# Tirs au but en Coupe du monde — contrôle (2026-11-30, mode autonome, pitch Rédac p-mx3nlq440)

Module `wc_shootouts.py` · données `wc_shootouts.csv` (générées et vérifiées par `wc_shootouts_data.py`).
Nuit de stade, écran noir, but éclairé ; carte TV des tirs ; mur des 360 tirs en bas. 148 BPM, 1 tir = 1 double croche (0,101 s).
Durée calculée 71,15 s (intro 1,62 · données 63,0 · outro 6,49). MP4 final : ffprobe 71,17 s (vidéo + audio, couverture 1/30 s comprise).

## Données
- Les 39 séances de tirs au but de la Coupe du monde masculine, 1982 → 2026, 360 tirs, dans l'ordre où ils ont été tirés
  (qui tire en premier, tireur, résultat). Résultat : marqué / arrêté / à côté-au-dessus / montant-barre.
- 2 sources par séance (colonnes `source1`, `source2`) :
  1982-2018 : RSSSF (tables/XXfull.html) + une source indépendante (FFF, DFB Datencenter, Irish Times, englandstats, UEFA,
  worldfootball.net, ESPN, Fox, Sports Mole) ; 2022 : Irish Times / RTÉ / Sky / CBS / 11v11 / Flashscore / olympics.com ;
  2026 : Sporting Life, Sky Sports, CBS, Yahoo Sports, DraftKings Network, NBC Miami (2026 = sources de second rang, recoupées
  par Al Jazeera pour les tireurs et les ratés).
- Contrôles automatiques (`python3 wc_shootouts_data.py`) : les équipes alternent ; score final et nombre de tirs par équipe
  = RSSSF penaltiestour.html pour les 39 séances ; totaux par Coupe du monde (marqués / tirés) = historicalsoccer.com
  (1982 9/12 · 1986 21/27 · 1990 28/38 · 1994 18/29 · 1998 20/28 · 2002 13/19 · 2006 21/33 · 2010 14/18 · 2014 26/36 ·
  2018 26/39 · 2022 26/41 · 2026 25/40) ; total 360 tirs, 247 marqués, 113 ratés (68,6 %).
- Bilans pays = RSSSF : Argentine 6-1, Croatie 4-0, Espagne 1-4, Pays-Bas 1-4 (les deux plus perdants).
- 2026 : 4 séances seulement (Paraguay-Allemagne, Maroc-Pays-Bas, Égypte-Australie, Suisse-Colombie) ; aucune en quarts,
  demies, match pour la 3e place ni en finale (Espagne 1-0 Argentine a.p.).
- Points discutés par les sources (n'influencent que l'étiquette du raté, jamais le score) : Valerón 2002 (à côté, 2 sources
  contre 1 « poteau ») ; Petit 2006 (raté ; une source parle d'une déviation de Robinson) ; Stojković 1990 (montant ou barre).

## Points vérifiés sur les frames
- Ordre de chaque séance = CSV (équipe qui tire en premier en haut, cyan ; l'autre en bas, ambre). Score du HUD = colonne score du CSV.
- Exemples : 1990 ENG-RFA « MUST SCORE · WADDLE » à 3-4, puis « WADDLE MISSES · W. GERMANY THROUGH » ; finale 1994 ITA 2-3 BRA,
  carte ITA ✕●●✕ / BRA ✕●●● puis Baggio ; 1998 FRA-ITA 2-1 après 5 tirs ; 2002 IRL 2-3 ESP (5 tirs chacun) ; finale 2022 FRA-ARG.
- Compteurs cumulés = CSV : fin #8 77 tirs / 58 marqués ; fin #15 144 / 101 ; fin #33 302 / 209 ; fin #35 320 / 222 ; fin 360 / 247 / 113.
- Bannières : « THE FIRST ONE » (1982) ; « BAGGIO OVER THE BAR » (finale 1994) ; « SWITZERLAND: 0 OF 3 » (2006) ;
  « ITALY: 5 OF 5 » (finale 2006) ; « CROATIA: 4 OF 4 · 4 SHOOTOUTS · 4 WINS » (2022) ; « ARGENTINA WIN THE CUP · 6TH SHOOTOUT
  WIN · 1 LOSS » (2022) ; refrain Espagne / Pays-Bas éliminés avec le bilan courant (Espagne 1re défaite 1986 … 4e 2022 « SPAIN: 0 OF 3 » ;
  Pays-Bas 1998, 2014, 2022, 2026 = 4e défaite, 1 victoire).
- Unités : point de penalty « 11 M · 12 YD » (SI puis US) dans l'intro.
- Lisibilité : rien de coupé ; les bannières restent 1,15 s et masquent alors la ligne du tireur suivant ; couverture refaite sur
  une image sans texte central (1998 FRA-ITA, 2-1).
- Position du ballon dans le but et plongeon du gardien = illustration (seul le résultat du tir est une donnée).
- Aucun mot sur la fabrication.

## Son
loop: Dm–B♭–Gm–A 148 BPM · tir = double croche ; 1er tireur = marimba grave, 2e = cloche aiguë ; n-ième tir d'une équipe = n-ième
degré de l'accord (la séance monte) · raté = fausse note (cluster ± 1 demi-ton désaccordé) + bruit (arrêt = choc sourd, poteau = tintement,
à côté = souffle) · avant le dernier tir de chaque séance : un temps de silence total · tir décisif marqué = accord + crash + foule ;
raté = coup sourd + note aigre · refrain : 3 notes qui descendent à chaque élimination de l'Espagne ou des Pays-Bas · drop : arpège de ré mineur sur le bilan.
Mesures : crête 0,89 ; RMS 0,13 ; part d'énergie 2-8 kHz 1,9 %, > 8 kHz 1,0 % (rien de strident).
