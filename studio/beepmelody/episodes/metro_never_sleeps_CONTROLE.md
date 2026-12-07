# metro-never-sleeps — contrôle des frames (étape 3 co-pilote, 7 déc. 2026)
Musique (étape 2, Guillaume : « inspire-toi du thème de la vidéo de Paris ») : squelette de « Midi · la suite » (la mineur, 132 BPM,
Am–F–C–G, instruments Atelier, arc des couches), metro_never_sleeps_mkscore.py -> render_score.js ; 1 jour = 4 mesures, 1 heure = 1 note
(0–7 h en noires, 8–23 h en croches : la ville accélère à 8 h) ; entrées (racine) -> note de l'accord, mi4–si5 ; lun = montée,
mar–ven = drops, week-end = respiration (cloche) ; drop = mer. 17 h + arpège cloche ; -14,0 LUFS ; énergie > 6 kHz 0,4 % (rien de strident).
Frames relues : 1,0 · 5,5 · 8,2 · 12,5 · 24,2 · 40,5 · 44,6 · 51,5 · 57,5 s + images clés de la carte.
- Chiffres affichés = CSV (asserts dans le module) : pic mer. 17 h 454 647 ; creux mar. 2 h 5 526 ; lun. 8 h 399 576 ; sam. 0 h 45 363
  = 2,5 × lun. 0 h (18 144) ; dimanche 2,08 M = moitié d'un jeudi (4 354 709) ; semaine 25 564 232 (« 25.6 MILLION »).
- Panneau jour/heure = heure de la note jouée ; graphe 168 barres, week-end en rose, repère rouge au pic, cumul « WEEK SO FAR ».
- Bannières : leur heure est écrite dedans (les heures défilent à 0,23 s en journée).
- Lisibilité : rien de coupé ; foule plafonnée à 4 rangées (91 personnes au pic), chute réduite pour ne pas toucher l'étiquette.
- Aucune mention d'IA ; comptages, pas d'unités physiques (SI/US sans objet).

## Rendu final (étape 4, 7 déc. 18:40 UTC — visuels validés « Ça me va »)
- music.wav = render_score(metro_never_sleeps_score.json) + arpège de cloche au pic (fa–la–do sur 1 octave, mix 0,32, réverb) via
  metro_never_sleeps_mkmusic.py, fondu 1 s, loudnorm 2 passes : -14,0 LUFS mesuré sur le MP4.
- ffprobe : 1080×1920, 30 i/s, 64,545 s (64,5 s + 1 image de couverture), h264 + aac.
- Planche contact (1 image / 3 s) relue : mêmes scènes que les images de la carte 3, bannières à leur heure, graphe complet à la fin,
  sources lisibles, rien de coupé. Couverture « 168 HOURS NONSTOP » sur le pic du mercredi (centre 3:4 lisible).
- Chiffres : asserts du module passés au rendu (pic, creux, sam. 0 h, dimanche, total semaine).
