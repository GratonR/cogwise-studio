# enso (el-nino-1950) — contrôle avant rendu, 2026-12-01

Pitch Rédac pitches/v-p-mx40hoxp-2 (Guillaume, mode autonome) : « Every El Niño since 1950, as music. This one broke the scale ».

## Vérification du risque signalé dans le pitch (2026 dépasse-t-il 1997 et 2015 dans l'ONI ?)
- NON, pas dans l'ONI (moyenne sur 3 mois) : dernière saison publiée JAS 2026 = +2.16 °C ; pics NDJ 1997 = +2.37, NDJ 2015 = +2.59 (NOAA CPC oni.ascii.txt, lu le 1er déc.). Le relatif (RONI, index officiel CPC) donne JAS 2026 = 1.7 (CPC, 26 oct.).
- Le record de TIME / Carbon Brief porte sur la valeur QUOTIDIENNE de Niño 3.4 (convention ONI) : +3.11 °C le 21 sept. 2026 contre +3.08 °C le 18 nov. 2015 (Carbon Brief 21-23 sept. ; TIME 30 nov. cite les deux chiffres).
- Donc, comme prévu par le pitch, le titre change : « Every El Niño since 1950 … and 2026 isn't done ». La vidéo montre l'ONI (1 note par hiver), puis le record quotidien clairement étiqueté « DAILY VALUE · NOT THE 3-MONTH INDEX », et finit sur la question « will 2026 beat it? » (record ONI à battre : +2.6 °C, 2015-16).

## Données (enso.csv, 77 lignes)
- 1950→2025 : saison NDJ (nov.–janv.) de l'ONI NOAA CPC ; 2026 : JAS (dernière saison publiée), étiquetée « JUL–SEP 2026 · LATEST ».
- 2e source : Golden Gate Weather Services (table ONI, millésime déc. 2025) : mêmes classes d'événements (très forts 1982-83, 1997-98, 2015-16 ; La Niña la plus forte 1973-74), pics à ≤ 0,16 °C près (NOAA recalcule la période de référence : 2015-16 2.59 vs 2.75, 1997-98 2.37 vs 2.40, 1982-83 2.12 vs 2.23, 1973-74 −2.04 vs −2.03). On affiche les valeurs NOAA actuelles.
- 2026 « still rising » : CPC 26 oct. 2026, « El Niño continues to strengthen » ; pic attendu nov.–janv. (Carbon Brief).

## Frames vérifiées (intro 0.3/1.8 s, 1955, 1962, 1969, 1973 bannière, 1982 bannière, 1989, 1991, 1995, 1997 bannière, 2002, 2009, 2015 bannière, 2022, pause, 2026, record quotidien, outro)
- Chiffres = CSV : 1973 −2.04 → −2.0 °C / −3.7 °F ; 1982 2.12 → +2.1 / +3.8 ; 1997 2.37 → +2.4 / +4.3 ; 2015 2.59 → +2.6 / +4.7 ; 2026 2.16 → +2.2 / +3.9 ; record quotidien +3.11 °C / +5.60 °F, ancien +3.08 / +5.54. (anomalies : °F = °C × 1,8)
- « LOWEST / HIGHEST SINCE 1950 » : −2.04 et +2.59 sont le min et le max de toute la table ONI 1950-2026.
- Classes : faible 0.5–0.9, modérée 1.0–1.4, forte 1.5–1.9, très forte ≥ 2.0 (El Niño) ; La Niña plafonnée à « strong ».
- Axe : haut = chaud (El Niño), bas = froid ; zéro et ±0,5 marqués ; échelle linéaire.
- Carte : la tache est dessinée (dit à l'écran « PATCH DRAWN, STRENGTH = DATA »), seule son intensité suit la donnée.
- Lisibilité : corrigés pendant le contrôle — bannières qui touchaient la carte, légendes du graphe sur les barres, « −0.0 », crédits sur la légende en outro, thermomètre retiré (masquait l'Amérique du Sud).
- Aucune mention d'IA.

## Musique
loop: Dm7–Bbmaj7–Fmaj7–Cadd9, 100 BPM · 1 hiver = 1 temps · ONI → degré dans l'accord (7 notes, G3–E5) · La Niña = marimba grave, El Niño = cloche, neutre = pluck doux · activité sur 3 ans → densité (charleston, clap, kick) · années froides = basse à l'octave grave, chaudes = nappe scintillante · pause d'une mesure avant 2026 · drop : 2026 + arpège, puis record quotidien · fin sur Csus4 non résolu (« pas fini »).
Énergie 2–8 kHz : 0,04–1,8 % selon les passages (pas d'aigu strident ; note la plus haute A5 = 880 Hz).

## Rendu
67,2 s (62–75 ✓), 1080×1920, 30 fps, piste audio AAC. Couverture : enso.cover.jpg (« Every El Niño since 1950 », image à 52 s).
