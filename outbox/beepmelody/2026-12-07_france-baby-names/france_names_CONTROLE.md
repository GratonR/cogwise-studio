# france-baby-names — contrôle avant rendu (7 déc. 2026)

Sujet choisi par Guillaume en réunion de Rédac (redac_meetings/2026-12-06-1649, point p10), mode autonome.

## Données (france_names.csv, 126 lignes, 1900 → 2025)
- Source 1 : INSEE, Fichier des prénoms, édition 2025, fichier national (insee.fr/fr/statistiques/8595130), 1900 → 2025.
  N°1 = rang 1 de l'année par sexe ; part = effectif du n°1 / total des effectifs de l'année pour ce sexe (prénoms rares compris).
- Source 2 : ThinkR « prenoms » (prenoms_france.rda, données INSEE, 1900 → 2021) : même n°1 les 122 années communes
  (0 différence de prénom, effectifs à ±0,5 %, arrondis INSEE à 5 dans l'édition récente).
- 2022 → 2025 : INSEE « Top 10 des prénoms » (insee.fr/fr/statistiques/8595099), Insee Première IP2127, communiqués
  2023 et 2024 + rapports de B. Coulmont (coulmont.com/varia/2025, 2026) : Louise et Gabriel n°1 chaque année.
- Note : le fichier INSEE couvre la France (hors Mayotte avant 2012), pas seulement la métropole. L'écran dit « FRANCE ».

## Frames vérifiées (PNG lus) : 0,9 · 3,6 · 14 · 22 · 28 · 29,3/29,5 · 30,3/30,6 · 31 · 43,5 · 47,2 · 54,8 · 59,8 · 61,2/61,4 · 63,6 · 66 s
| Moment | À l'écran | CSV |
|---|---|---|
| 1900 | Marie 20,6 % = 1 sur 5 ; Jean 8,0 % = 1 sur 13 | 20,61 ; 7,99 |
| 1943 | « JEAN PEAKS 14 % » | 13,98 (max garçons) |
| 1955 | Martine 5,1 % (une seule année), Marie revient 1956-1958 | 5,13 |
| 1958 | « JEAN FALLS after 58 years in a row », Philippe 5,2 % | Jean 1900-1957 ; 5,18 |
| 1959-61 | Brigitte, Catherine, Sylvie | ok |
| 1989 | « KEVIN! #1 for 6 years (1989-1994) », 2,9 % | 2,87 |
| 1997 | « LÉA: 8 years on top 1997-2004 » | ok |
| 2014 | « 1.3 % of girls = 1 in 79 » (Jade) | 1,27 |
| 2025 | Louise 1,1 %, Gabriel 1,5 % | 1,07 ; 1,53 |
| fin | « THE #1 SHRANK 19× » 20,6 % → 1,1 % | 20,61 / 1,07 = 19,3 |
| outro | Marie 58 ans au total (55 + 3), Jean 58 ans d'affilée | ok |
- Unités : pourcentages (pas d'unité SI/US).
- Axes : hauteur de la tour = part (1 bloc = 1 %), règles 5/10/15/20 % ; frise du bas = règnes de gauche (1900) à droite (2025).
- Lisibilité : rien de coupé après correction (titre d'intro élargi, bannières 1955-1961 re-séquencées sans chevauchement,
  bannière 2025 en deux lignes, ligne de source raccourcie). Aucun mot sur la fabrication.

## Musique
Valse musette 3/4, 132 BPM, 1 année = 1 temps, Am–Dm–E–Am puis C–F–G–C à partir de 1960 (années de valse des prénoms).
Donnée → degré dans l'accord (part du n°1, échelle log, 1,5 octave max) + motif propre au prénom ; filles sur le temps,
garçons sur le « et ». Chaque nouveau n°1 = nouveau timbre pour la voix de ce couloir (9 instruments) + cloche + trait d'accordéon.
Break 1955 (Martine) : batterie coupée, sa note = fa sur mi (2de phrygienne). Drop : 2025 → crash + arpège, accord final.
Contrôle spectral : centroïde ~2,1–2,5 kHz sur les passages chargés (crashs adoucis), pas de glissando. -14,3 LUFS intégrés.

## Rendu
67,37 s (cible 62–75), 1080×1920, 30 fps, AAC ; couverture « 1 in 5 girls was Marie » ; stems ; partition Atelier (940 événements).
