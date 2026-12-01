# Format long « Inside your machine »

Un épisode = on lance l'appareil et on suit le cycle de bout en bout (~2 min 30 à 3 min), voix locale.
Les photos et vues éclatées ne servent que de patron : jamais à l'écran.

Chaîne de fabrication (exemple : `lave-linge/`) :
1. `<appareil>-anatomie.md` : placement des pièces validé par Guillaume (fait foi).
2. `scenes.json` : vues SVG (face, dos, dessus…), chaque pièce dans un groupe `id`.
3. `script.json` (lot `R`) : un beat par phrase ; `make2.py` associe à chaque beat
   (étape du cycle, scène, pièces allumées, flux, mot-clé, effet).
4. Voix : `tools/voice_queue.py` (send puis `wait JOB voix_R`) → voice.mp3 + starts.json.
5. `python3 make2.py` → long_R.html + audio_R.wav ; `node ../engine/rec.js long_R.html frR` → images 30 i/s ;
   ffmpeg (libx264 veryfast crf 20, loudnorm -14 LUFS).
Moteur : `engine/long_tpl.html` (barre d'étapes START→DONE, scènes, flux animés, cuve suspendue `float`, coupe `axe`).
