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

## Étape 3 validée + jour/nuit (2 déc. 2026, 16:40 UTC)
Décision 3 : « Ça me va » + « Faire varier jour nuit pour matcher la data ».
- Toute la scène suit l'heure de la note jouée : nuit 22 h–5 h 30, aube 5 h 30–7 h 30, crépuscule 19 h–22 h (nightness()).
  La nuit : rue, hall, quai et bas d'écran assombris vers un bleu nuit, lampes du hall et réverbère allumés (halo chaud),
  fenêtres éclairées ; le jour : lampes éteintes, carrelage blanc.
- Carte du nombre d'entrées : fond crème le jour, bleu nuit + texte crème la nuit (bascule sur la note d'une heure de nuit) -> lisible partout.
- Corrigé : 2 bannières superposées vers 29,4 s (Saint-Lazare + « SO 8 AM IS THE RUSH? ») -> une seule bannière à la fois.
- Frames relues : 1,5 · 5 · 6,5 · 9 · 22 · 27,9 · 29 · 29,6 · 31 · 46 · 53 · 59,5 · 66,5 · 69 · 70 · 71 · 73,5 s + planche contact (1 image / 4 s).
- Chiffres inchangés : 8-9 h 420 955 · 17-18 h 432 179 · 18-19 h 441 117 · Saint-Lazare 8-9 h 19 922.
- Musique : render_score (midi-suite-courte + data motif, 139 notes = 139 données), loudnorm 2 passes -14,0 LUFS. Durée 74,6 s.

## Retouche outro (2 déc. 2026, 17:20 UTC) — « rajoute quelques frames pour l'outro »
- Outro démarre juste après la dernière note (70,96 s) au lieu de 72,3 s : 4,0 s au lieu de 2,3 s ; durée totale 74,6 -> 75,0 s (limite 62–75 s respectée).
- Source lisible en plein 72,0 -> 74,2 s (avant 73,3 -> 73,8 s), fondu final 0,8 s inchangé.
- Tout le reste identique : données, musique (même music.wav, -14,0 LUFS), visuels, bannières ; seules T_OUTRO et TOTAL changent.
- Frames relues : 69,5 · 70,96 · 71,2 · 71,7 · 72,3 · 73 · 73,9 · 74,5 · 74,95 s + planche contact (1 image / 4 s) + planche 70–75 s (2 img/s).
