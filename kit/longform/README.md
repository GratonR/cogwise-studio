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

## Publier (programmer) un format long — toutes chaînes
Déclencheur : message de la tâche qui commence par « FORMAT LONG » et contient « PUBLICATION » (bouton « Programmer la sortie »
de la page Format long = le go de Guillaume). Vérifie le go dans la base : longform/<id> avec ok_h et ok_v à true et pub_req_at présent.
Sans ça, ne publie rien (carte decision). Si longform/<id>.pub_ids existe déjà, le script saute ce qui est fait (rejouable).
1. Écris dans longform/<id> le champ `pub` (anglais, voix de la chaîne : Cog pour Cogwise, Bip pour BeepMelody, jamais de mention d'IA) :
   `{youtube: {title (≤ 100 car., PAS de #Shorts), description (accroche, sources s'il y a des données, chapitres « 0:00 … » si utiles),
   tags[], playlist_id?}, captions: {facebook, instagram, tiktok, x}}` ; la légende X (≤ 250 car.) contient `{YT}`, remplacé par le lien YouTube.
2. `python3 -I tools/publish_long.py --doc lf.json --shared keys.env --chan-keys <clés chaîne> --at <UTC ISO> [--yt-refresh …] --yt-category <27|28> --out result.json`
   (lf.json = le champ data de longform/<id> avec pub ; heure de Paris → UTC avec zoneinfo). Cogwise : `--chan-keys keys.env --yt-refresh yt_token.txt --yt-category 27` ;
   BeepMelody : `--chan-keys chan_keys.txt --yt-category 28`. Le script fait tout : YouTube 16:9 privée jusqu'à l'heure puis publique,
   Reel Facebook programmé (9:16), Instagram/TikTok (9:16) et X (video_x + lien YouTube) programmés dans Buffer. Ne refais pas ces appels à la main.
   Supprime les fichiers de clés ensuite.
3. Écris dans longform/<id> : statut `programme`, pub_at, pub_ids (= result.ids), links (YouTube/Facebook connus tout de suite ; les autres vides),
   pub_note (une phrase). Pour chaque plateforme en erreur : carte requests/"manual-lf-<id>-<plateforme>" (type blocker, lien de la vidéo à télécharger,
   légende à coller). Notifie un bilan court. Fin.
