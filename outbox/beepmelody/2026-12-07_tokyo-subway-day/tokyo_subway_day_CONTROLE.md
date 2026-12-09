# tokyo-subway-day — contrôle des frames (étape 3 co-pilote, 7 déc. 2026)
Décisions : 1 = « total » (tout le rail de la région, 1 personne = 0,1 % des arrivées du jour) · 2 = « citypop » (120 BPM, ré majeur, Gmaj7–F#m7–Em7–A7).
Module : tokyo_subway_day.py (musique = liste d'événements EV, timbres Atelier ; scène dessinée dans le module, moteur non modifié).
- Durée : 70,5 s (intro 2 mesures, 1 heure = 2 mesures, midi 10 h–16 h = 1 mesure par heure avec le repère « >> » dans le HUD, outro 2 mesures).
- Musique : boucle fixe ; notes par mesure = part de l'heure (21,0 % = 16 doubles-croches) ; degré dans l'accord (1,5 octave max) ;
  (a) carillon de quai d'ouverture, (b) carillon une octave plus haut + crash sur 8 h, (c) silence sur le dernier temps de 9 h, (d) arpège qui ferme le mur ;
  carillon normal à 18 h, carillon lent au dernier train. Filtré à 7 kHz, pas de sirène (aucune hauteur continue).
- Foule : 1 000 personnes au total (somme des arrivées ×10 arrondies) ; 210 à 8 h, libérées groupe par groupe sur les notes de cloche des arrivées.
- Chiffres affichés = CSV : 7 h montées 19,3 % (19,297) · 8 h arrivées 21,0 % (21,011), montées 13,0 % (12,987) · 48,4 % des trajets domicile-travail
  finissent 8–9 h (commute/alight 48,373) · 9 h 9,4 % / 6,1 % · 10 h 5,0 % · 18 h 8,2 % (8,248) · Tōzai 2025 7:50–8:50 = 160 % (peak2025.csv).
- Pourcentages : pas d'unité SI/US. Réserve MLIT affichée dans l'outro (« evening trips likely undercounted »). Titre « trains » (pas « subway »).
- Frames relues : 1 · 1,5 · 3 · 6 · 13 · 13,5 · 14,9 · 15 · 15,5 · 16,5 · 16,9 · 18,5 · 25 · 36 · 39 · 39,6 · 45 · 52 · 60 · 64,2 · 67 · 67,5 · 68 · 69 s.
- Corrigé pendant le contrôle : foule qui débordait sur le toit du train (32 par rang, rangs de 6 px, apparition par le bas) ;
  « AFTER MIDNIGHT » qui touchait la flèche « < 11P » → « AFTER 12 AM » ; étiquettes 11P/12A+ superposées ; légende du graphe sous le titre ;
  repère « >> » caché par le HUD ; titre de l'outro trop large ; « ALL ARRIVALS » → « THE DAY'S ARRIVALS ».
- À noter : la carte compte les arrivées au fil des notes (ex. 19,0 % puis 21,0 %), le graphe montre directement la valeur de l'heure.

## Retravail r2 — étape 3 « visuels » (7 déc. 2026, ~18:50 UTC)
Décisions : r1 « tozai » (1 note = 1 train Tōzai Kiba → Monzen-nakachō), r2 « paris » (Midi · la suite courte, La mineur 132 BPM, instruments de Paris).
- Partition : `tokyo_subway_day_r2_score.py` (1 h = 2 mesures, densité des notes = fréquence réelle des trains ; 16es à l'heure de pointe),
  rendu par `tokyo_subway_day_render.js` (copie de tools/render_score.js + notes libres : une section Atelier boucle une mélodie de 4 mesures).
  291 notes = 291 trains (assert), dernière note 70,05 s ; drop à 8 h = 10,96 s ; loudnorm 2 passes -14,0 LUFS.
- Module vidéo `tokyo_subway_day_r2.py` : quai de Monzen-nakachō, une rame inox à bande bleu ciel (cabine, portes, fenêtres, bogies, pantographe) entre à chaque note.
- Frames relues : 1,5 · 1,8 · 3 · 5 · 8,5 · 11,2 · 11,3 · 12,2 · 12,9 · 13,6 · 16 · 20 · 39 · 40 · 40,5 · 45 · 47 · 58 · 66 · 70,3 · 72,5 · 73 · 73,2 · 74 s.
- Chiffres = CSV : trains par tranche (tozai.csv, somme 291), 1 424 places/train (capacité ÷ trains, toutes tranches), 291 × 1 424 = 414 384 places ;
  pointe 2025 (peak2025.csv) : 27 trains, 64 800 voyageurs, 40 500 places, 160 % → 2 400/train, un train toutes les 2 min 13 s ; 10 h = 13 trains = moitié de 8 h (26).
  « ABOUT 2,400 ABOARD » seulement sur les trains de 8:00–8:59 (fenêtre de l'enquête 7:50–8:50).
- Heure du HUD : interpolée dans la tranche ; avant 7 h et après minuit, l'écran dit « BEFORE 7 AM » / « AFTER MIDNIGHT » (heure du 1er/dernier train non sourcée).
- Corrigé : sous-titre du panneau qui débordait, HUD qui chevauchait (« WEEKDAY » retiré), « ~ » illisible → « ABOUT », ligne finale trop large, reste du panneau sous l'outro,
  bannière « SCHOOL'S OUT » (non sourcée) → « A FEW MORE TRAINS » (14/h contre 12/h).
- Comptages : pas d'unité SI/US. Aucune mention d'IA.

## Retravail r3 — rendu final (7 déc. 2026, ~19:50 UTC)
Décision r3 : « Ça me va » (image validée telle quelle).
- Partition re-rendue (même script), loudnorm 2 passes → -14,0 LUFS, piste complétée de silence jusqu'à 74,6 s.
- Rendu complet tokyo_subway_day_r2.py : 74,62 s (ffprobe), 1080×1920, -14,0 LUFS mesuré sur le MP4.
- Couverture « 2,400 PEOPLE IN EVERY TRAIN » (fond à 12,2 s, 8 h), 1re image.
- Planche contact relue : 0 · 0,5 · 5 · 11,5 · 13 · 25 · 45 · 50 · 60 · 68 · 71 · 73,5 s — rien de coupé, compteurs cohérents (train n × 1 424 = places), graphe complet à la fin.

## Retravail r4 — foule « façon Paris », rendu final (9 déc. 2026, ~16:35 UTC)
Décision r4 : A « Façon Paris (petits, ils tombent) » → `tokyo_subway_day_r4.py`, TSD_CROWD=a (désormais par défaut).
- Données, partition et musique inchangées (plan.json / music.wav de r3) : 291 notes = 291 trains, 1 424 places/train, pointe 2025 = 2 400/train, 160 %.
- Foule : 1 personnage = 100 personnes ; 14 = train plein (1 424) ; à 8 h, 24 personnages (2 400) dont 10 marqués « no room ». Bandeau « 1 COMMUTER = 100 PEOPLE ».
- Frames relues (module) : 1,5 · 5 · 11,2 · 12,2 · 13,6 · 16 · 25 · 40 · 58 · 66 · 70,3 · 73,5 s ; planche contact du MP4 : 0 · 0,5 · 5 · 11,5 · 13 · 25 · 45 · 50 · 60 · 68 · 71 · 73,5 s.
  Rien de coupé, compteurs cohérents (train n × 1 424), foule sous le train, graphe complet à la fin.
- ffprobe 74,62 s, 1080×1920, -14,0 LUFS. Couverture « 2,400 people in every train » (fond 12,2 s). Aucune mention d'IA.
