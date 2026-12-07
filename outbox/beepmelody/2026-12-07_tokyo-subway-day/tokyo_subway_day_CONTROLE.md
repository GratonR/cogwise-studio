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
