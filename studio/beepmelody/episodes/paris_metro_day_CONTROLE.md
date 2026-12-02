# paris-metro-day — contrôle des frames (étape 3 co-pilote, 2 déc. 2026)
Frames relues : 1,5 · 2 · 9 · 16 · 17 · 18,5 · 22 · 27,9 · 28,6 · 31 · 46 · 46,2 · 53 · 59 · 59,5 · 66,5 · 70 · 73,5 · 73,6 s.
- CORRECTION DONNÉES : 2 stations (Mairie de Saint-Ouen, Maison Blanche, desservies par 2 lignes) avaient 2 profils horaires
  dans le CSV -> comptées deux fois (total 4 269 011/jour). Profils moyennés : total 4 225 256/jour (≈ 4 225 424 de DATA.md).
  Data motif régénérée (mkdata + même normalisation log par section) puis musique re-rendue (render_score).
  Nouveaux totaux réseau : 8-9 h 420 955 · 17-18 h 432 179 · 18-19 h 441 117 (soir > matin de 20 162, +4,8 %).
- Chiffres affichés = CSV (139/139 valeurs station×heure vérifiées), totaux par heure = somme des 318 stations.
- Max de la journée : Saint-Lazare 8-9 h, 19 922 entrées (note à 27,78 s, bannière).
- Comptages, pas d'unité SI/US. Écran : « AVG WEEKDAY », source + « EST. » dans l'outro.
- Lisibilité : corrigé chevauchement légende foule / sous-titre, étiquettes d'heures, repère « 8 AM ».
- Noms de stations développés (BOB.P.PICASSO -> BOBIGNY-PICASSO…), CLICHY ST-OUEN laissé tel quel (CLICHY-SAINT-OUEN).
