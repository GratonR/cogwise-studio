# paris-metro-day — données (étape 1 co-pilote, 2 déc. 2026)
- Métro RATP (CODE_STIF_TRNS 100, CODE_STIF_RES 110, 318 stations), jour ouvré hors vacances (JOHV).
- Entrées station×heure = moyenne des validations/jour sur 52 jours JOHV du T1 2026 (5 jan.–20 fév., 9–31 mars) × part horaire du profil IDFM « T1 » (JOHV).
- Fichiers IDFM récupérés via la copie publique https://raw.githubusercontent.com/solenesct/affluence/HEAD/data/ (portails IDFM/data.gouv bloqués depuis le conteneur) :
  1er-trimestre-validations-reseau-ferre-nombre-validations-par-jour.csv ; validations-reseau-ferre-profils-horaires-par-jour-type-1er-trimestre.csv (recoupé avec ...-4eme-trimestre.csv : écart ≤ 0,3 pt aux heures de pointe).
- « Moins de 5 » compté 2. Total réseau ≈ 4 225 424 validations/jour. Résolution source : 1 h (TRNC_HORR_60).
- Réseau par heure : 8h-9h 426 463 · 17h-18h 436 805 · 18h-19h 445 400 · 10h-11h 170 551.
- 2 déc. (étape 3) : doublons corrigés (Mairie de Saint-Ouen, Maison Blanche : 2 profils horaires -> moyenne). Total ≈ 4 225 256/jour ;
  8h-9h 420 955 · 17h-18h 432 179 · 18h-19h 441 117.
