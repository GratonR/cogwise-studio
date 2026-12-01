# earth-2100 — format long BeepMelody (1er essai), contrôle avant rendu (2026-12-01)

Demande de Guillaume : formats longs BeepMelody, ~3 min et quelques, « extrapoler avec les différents modèles de température », stats carrées.
Choix validés : les 5 futurs l'un après l'autre (du plus sobre au pire) ; chute = politiques actuelles (ONU).

## Durée et format
- 192,4 s (3 min 12), 1080×1920, 116 BPM. Vertical > 3 min : YouTube le traite en vidéo longue (pas en Short).
- Hors règle 62–75 s de METHOD.md : c'est le format long expérimental, pas un short.

## Données (earth_2100.csv, 2 sources par chiffre)
- Passé 1940 → 2025 : ERA5 annuel vs 1850-1900 (même série que earth_fever, déjà recoupée : C3S bulletin CSV + GCH 2025).
- 2026 : prédiction statistique C3S +1,56 à +1,61 °C (95 %), « 2e plus chaude, ~80 % » — 2 pages Copernicus (oct. 2026 + suivi 2026).
  Seule la fourchette est écrite, jamais un point milieu.
- Futurs : GIEC AR6 GT1, tableau SPM.1, 15 meilleures estimations + fourchettes « very likely » (2021-2040, 2041-2060, 2081-2100)
  — site IPCC (SPM) + JMA (même tableau, 15 valeurs identiques) ; HKO recoupe les fourchettes 2081-2100 de SSP1-1.9, 2-4.5, 5-8.5.
- Politiques actuelles : environ +2,8 °C ce siècle — UNEP Emissions Gap Report 2025 (page officielle) + Eos.
- Ligne de chaque futur : dessin qui relie la moyenne ERA5 observée 2006-2025 (1,13 °C, posée en 2016) aux moyennes GIEC
  posées au milieu des périodes (2030, 2050, 2090), plate après 2090. Dit à l'écran : « IPCC 20-YEAR AVERAGES, JOINED »
  et « LINES JOIN THE 20-YEAR AVERAGES ». Les valeurs des années intermédiaires s'affichent dans le HUD (1 décimale) :
  ce sont des points de la ligne ; la bande sous le HUD donne toujours la valeur GIEC officielle de la période en cours.
- °F = Δ × 1,8 (écart de température).

## Frames vérifiées (2,5 · 30 · 50 · 55 · 60 · 64 · 70 · 80 · 85 · 128 · 132 · 150 · 172 · 178 · 182 · 190 s)
- Intro, passé (identique au short), 2026, carrefour, 5 futurs (étiquette, 2050s, fin 2081-2100), finale ONU, tableau final + sources.
- Corrigé : « ~ » absent de la police VT323 (s'affichait « N ») → remplacé par « ABOUT » ; bandeau 2026 raccourci ; bannière finale raccourcie.

## Son
- Passé = earth_fever (Fm–D♭–A♭–E♭, modulations à +1 °C et +1,5 °C).
- Futurs : 1 note / 2 ans ; tonalité +1 demi-ton au-dessus de +2, +3, +4 °C ; couches selon la valeur
  (pad > 1,5 ; basse en croches > 2 ; arpège > 2,5 ; batterie 4 temps > 3 ; battement de cœur > 4) ;
  timbre par futur : mallet, mallet, cloche, lead, lead ; boom à la fin de SSP3-7.0 et SSP5-8.5 ; retour « tic-tac » à 2026 entre chaque futur.
