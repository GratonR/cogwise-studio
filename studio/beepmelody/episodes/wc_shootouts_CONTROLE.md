# Tirs au but en Coupe du monde — contrôle v2 (retravail du 2026-12-01)

Remarque de Guillaume (validate-wc-shootouts) : « Trop rapide, trop de dates. Musique pas assez hype. »
Portée cochée : musique, données, rythme, visuels. Titres et légendes mis à jour seulement là où les chiffres ont changé.

## Ce qui change
- **Données** : on ne garde que les demi-finales et finales tirées aux tirs au but : **8 séances, 72 tirs, 18 ratés (25 %)**
  au lieu de 39 séances / 360 tirs. Même CSV vérifié (`wc_shootouts.csv`, 2 sources par séance), filtré dans le module
  (`ROUNDS = SEMI-FINAL, FINAL`). Aucune en 2026 (pas de tirs au but en demi ni en finale).
  1982 RFA-FRA 5-4 · 1990 ARG-ITA 4-3 · 1990 RFA-ANG 4-3 · 1994 BRA-ITA 3-2 (finale) · 1998 BRA-NED 4-2 ·
  2006 ITA-FRA 5-3 (finale) · 2014 ARG-NED 4-2 · 2022 ARG-FRA 4-2 (finale).
- **Rythme** : 1 tir = 1 temps à 128 BPM (0,47 s) au lieu d'une double croche à 148 (0,10 s) : 4,6× plus lent.
  2 temps d'annonce avant chaque séance, 2 temps de montée avant le tir décisif, 3 temps après (6 pour une finale).
- **Moins de dates** : 8 dates au lieu de 39 ; plus de carte « année » qui clignote, la date n'est que dans le HUD et
  dans l'annonce de la séance. Le mur du bas = une ligne par séance, sans dates.
- **Musique** : house de stade en mi mineur, Em–C–G–D, 128 BPM, grosse caisse sur chaque temps, clap 2 et 4, charleston
  ouvert à contretemps, basse pompée à contretemps. 1er tireur = cuivre (stab), 2e = cloche ; n-ième tir = n-ième degré
  de l'accord (≤ 1,7 octave). Raté = fausse note. Avant le tir décisif : l'orchestre coupe, roulement de caisse claire
  16es puis 32es + montée de bruit (le build), puis le drop. Finales : cors de stade. Refrain : 3 notes qui descendent à
  chaque élimination de la France (3 fois). Outro : arpège de mi mineur + accord final.
  Mesures : crête 0,89 ; RMS 0,144 ; énergie 2–8 kHz 4,6 %, > 8 kHz 2,3 % (rien de strident, pas de glissando).

## Durée
`info` : 66,09 s (intro 0,94 · données 59,5 · outro 5,62). MP4 final : ffprobe 66,13 s (vidéo + audio, couverture comprise).

## Points vérifiés sur les frames (preview + planche contact)
- Scores finaux du HUD = CSV = RSSSF : FRA 4-5 FRG ; ITA 3-4 ARG ; ENG 3-4 FRG ; ITA 2-3 BRA ; BRA 4-2 NED ; ITA 5-3 FRA ;
  NED 2-4 ARG ; FRA 2-4 ARG (équipe qui tire en premier à gauche).
- Cartes de tirs = colonne outcome (ex. finale 1994 ITA ✕●●✕✕ / BRA ✕●●●).
- Compteurs : fin 72 tirs / 54 marqués / 18 ratés.
- Bannières : THE FIRST ONE (1982) · HOSTS ITALY OUT / 2 SAVED (1990, Donadoni et Serena arrêtés) · WADDLE MISSES /
  ENGLAND OUT · BAGGIO OVER THE BAR / BRAZIL WIN THE CUP · NETHERLANDS OUT / 2 SAVED (Cocu, R. de Boer) ·
  ITALY: 5 OF 5 / ITALY WIN THE CUP · DUTCH OUT AGAIN / 2ND SEMI LOST ON PENS · ARGENTINA CHAMPIONS / 3 OF 3 IN SEMIS & FINALS.
- Outro : 72 tirs, 18 ratés (25 %), Argentine 3-0, Brésil et RFA 2-0, France 0-3 (bilans calculés et assertés dans le module).
- Unités : point de penalty « 11 M · 12 YD ». Rien de coupé (bannières raccourcies pour tenir dans 360 px), aucun mot sur la fabrication.
- Couverture : finale 2006 (ITA 3-1), titre « WORLD CUP SEMIS & FINALS ON PENS ».

# Contrôle v3 (retravail r1/r2, 2026-12-01) — après « Ça me va » à l'étape 3 (decision-wc-shootouts-r2)
- 2026 retiré (aucune séance de tirs au but en demi ou finale) : 8 séances 1982-2022, 72 tirs, 18 ratés, mêmes données et même musique.
- Chaque tir animé selon le vrai placement (`wc_kick_placement.csv`, sources par tir) : côté connu 55/72, plongeon 48/72 ;
  sinon ballon au centre, gardien grisé, mention « SIDE NOT ON RECORD ».
- Frames relues sur la vidéo finale (1,5 · 6,5 · 7,6 · 13,5 · 14,4 · 21,3 · 27,9 · 28,6 · 35,9 · 41 · 43,4 · 51,3 · 57,9 · 58,8 · 63 s) :
  scores HUD = CSV (FRA 4-5 FRG, ITA 3-4 ARG, ENG 3-4 FRG, ITA 2-3 BRA, BRA 4-2 NED, ITA 5-3 FRA, NED 2-4 ARG, FRA 2-4 ARG),
  compteurs finaux 72 / 54 / 18, outro 1982-2022, « 11 M · 12 YD », rien de coupé.
- ffprobe : 66,13 s (vidéo + audio). Couverture : finale 2006 (ITA 5-3, --at 43.4).
