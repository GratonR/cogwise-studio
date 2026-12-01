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
6. Deux formats à chaque épisode, même timeline et même voix : 16:9 pour YouTube (en vertical < 3 min, YouTube le classerait en Short)
   et 9:16 pour Facebook, Instagram, TikTok, X (`python3 make2.py v` puis `W=1080 H=1920 node ../engine/rec.js long_Rv.html frRv`).
   Guillaume valide les DEUX versions : `video` (16:9) et `video_v` (9:16) dans longform/<id>.
7. Version X tronquée (< 2 min 20, avec lien vers YouTube) : `video_x`. Son : loudnorm en 2 passes (I=-14, TP=-1.5, linear).
8. Aperçus pour le Control Room (la page ne lit pas GitHub) : versions légères
   (`-vf scale=-2:540 -c:v libx264 -crf 30 -c:a aac -b:a 96k`, < 20 Mo) envoyées en assets de l'appli
   (Artifact publish, url = l'appli, asset: true) → champs `prev_h`, `prev_v`, `prev_x` = « /_blob/… ».
   `video`, `video_v`, `video_x` restent les URL raw GitHub (servent à la publication).
Moteur : `engine/long_tpl.html` (barre d'étapes START→DONE, scènes, flux animés, cuve suspendue `float`, coupe `axe`).
