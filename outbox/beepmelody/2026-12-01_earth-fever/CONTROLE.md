# earth-fever — contrôle avant rendu (2026-12-01, mode autonome, pitch pitches/v-p-mx40hoxp-1)

## Données (earth_fever.csv)
- **86 années 1940 → 2025**, anomalie annuelle vs 1850-1900, ERA5 : fichier C3S
  `sites.ecmwf.int/data/c3sci/bulletin/202610/press_release/C3S_Bulletin_PR_202610_timeseries_annual_global_surface_temperature_anomalies_ref1850-1900_prediction_DATA.csv`
  (méthode : anomalie 1991-2020 + 0,88 °C). Recoupé avec le communiqué C3S GCH 2025 : 2025 = 1,47 °C ✓ (CSV 1,4714), 2024 = 1,60 °C ✓ (1,5994),
  2023 = 2025 + 0,01 ✓ (1,4828). Une seule série source (ERA5) : c'est la donnée de référence de Copernicus, publiée dans deux produits C3S.
- **Novembre 2026** : série d'événements = les 10 jours d'affilée au-dessus de +2 °C et le pic +2,3 °C (28 nov., plus haute valeur journalière)
  — TIME 30 nov. (Copernicus Climate Pulse) + Meridian / New Scientist (Copernicus) + News Minimalist. Ancien record : 3 jours (fév. 2024), mêmes sources.
  « Pas le seuil de Paris (moyenne ~20 ans) » : citation TIME + News Minimalist.
- Forme des 10 notes / points : ERA5 journalier Climate Pulse (`era5_daily_series_2t_global.csv`, colonne ano_91-20, 19 → 28 nov.,
  28 nov. = PRELIMINARY). Les hauteurs des points = ano_91-20 + 0,915 (calé sur le pic +2,3 annoncé) : DESSIN SEULEMENT, aucune de ces valeurs n'est écrite à l'écran.
  Recoupement : 17 nov. 2023 (1er jour > 2 °C, 2,06 annoncé) ↔ ano_91-20 = 1,155 → décalage ≈ 0,90, cohérent.
- Titre du pitch « every day since 1940 » non retenu tel quel : la série journalière vs 1850-1900 n'est pas publiée en texte ;
  l'épisode joue chaque ANNÉE depuis 1940 puis chaque jour de la série record (dit à l'écran : « EVERY NOTE = ONE YEAR SINCE 1940 », « NOV 2026 · DAILY »).

## Frames vérifiées (intro 1 s / 3 s, 1980, 1996, 2011, 2022, 2023, pause 2026, jours 1, 4, 10, pic, outro)
- Chiffres affichés = CSV : 1940 +0,19 °C · +0,35 °F ; 1956 plus froide (0,033) ; 1980 1re > +0,5 ; 1998 nouveau max 0,90 ; 2010 1re > +1 (1,0098) ;
  2016 record 1,32 ; 2023 record 1,48 ; 2024 1,60 · 2,88 °F, 1re > 1,5 ; 2025 1,47 = 3e. °F = Δ × 1,8 (écart de température, pas conversion absolue).
- Pic +2,3 °C · +4,1 °F ; +2 °C · +3,6 °F ; « 10 DAYS IN A ROW », « OLD RECORD: 3 DAYS (FEB 2024) », « PRELIMINARY DATA · 28 NOV 2026 ».
- Axes : haut = plus chaud (thermomètre 0 → 2,4, graphe annuel 0 → 2,4 avec lignes +1,5 / +2 ; graphe journalier 1,9 → 2,4, ligne +2).
- Lisibilité : bannières centrées sous le globe (x = 160) sans toucher le thermomètre ; étiquette +2.3 au-dessus du point 10 sans chevauchement ;
  rien de coupé. Aucun mot sur l'IA ou la fabrication.
## Son
loop: Fm–D♭–A♭–E♭ 116 BPM · année → degré dans l'accord (1,5 oct.) · courbe → couches (basse en croches > +0,5, arpège > +1, nappe > +1,5) ·
modulation +½ ton à la 1re année > +1 °C (2010) et > +1,5 °C (2024) · pause « 2026 » : tic-tac seul · 10 jours = cloche + battement de cœur + tic ·
drop : +2,3 °C + arpège. Mesure : énergie 2–8 kHz ≤ 3,3 % par tranche de 4 s, pas de sirène.
Rendu 70,37 s.
