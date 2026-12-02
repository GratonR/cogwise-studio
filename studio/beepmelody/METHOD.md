# BeepMelody — méthode de production d'un épisode

BeepMelody = chaîne anglophone de shorts **data + musique, sans voix** (pixel art, 1080×1920, 30 fps).
Une vidéo = un phénomène, une période ou une série d'événements qu'on **entend** : la donnée devient une
CHANSON : une boucle fixe (basse + batterie, grille d'accords), la donnée choisit les notes dans l'accord et pilote
l'arrangement ; les événements tombent sur la grille, l'image reste synchrone. Musicalité d'abord (règle du 23/11). Public visé : curieux, attention courte (TDAH).

Format du registre : `data-sonification` (`studio/FORMATS.json`). Moteur réutilisé tel quel :
`studio/this-melody-is/engine` (v2.py, pi.py, pi_audio.py). **On ne modifie pas ces fichiers** ; tout ce qui est
propre à BeepMelody vit dans `studio/beepmelody/episodes/`.

## Référence d'inspiration (Guillaume, 11 nov.) — `studio/beepmelody/references/this-melody-is-us/`
La vidéo « This Melody Is Us » (moteur `pop4.py`) est l'esprit de la chaîne : **une scène vivante où chaque note se voit arriver
quelque part** (globe, carte, lieu, objet), la règle « every bip = … » annoncée d'entrée, le rythme qui suit la densité de la donnée,
des événements dramatiques (boom, écran rouge), un HUD discret et des jalons qui claquent. Lis son README avant de proposer des angles.
À éviter : un épisode qui n'est qu'un tableau, des barres ou une courbe. Le graphe reste un petit repère, jamais le cœur de l'image.
Dans chaque carte « Données et titre », au moins une option doit être une scène de ce type.

## Règles non négociables
- **Jamais de publication sans le « go »** dans le Control Room (carte de validation).
- **Durée : 62 à 75 s** (cible 64–70 s). Jamais sous 62 s (rémunération TikTok > 1 min, marge contre le rognage). Trop court → un événement ou un palier de plus ; trop long → on retire des événements, on ne change pas le tempo pour tricher.
- **Exactitude** : chaque chiffre, date, record vérifié sur **≥ 2 sources fiables** ; la donnée est un CSV avec colonne source, à côté du module. Pas de valeur inventée « pour la mélodie ». Si une donnée est un modèle ou une estimation, l'écran le dit (« est. », « model »).
- **Unités : SI d'abord, puis l'équivalent US** à l'écran (« 39 045 m · 128 100 ft », « -56 °C · -69 °F »).
- **Aucune mention d'IA**, ni de la fabrication, nulle part (écran, titres, légendes, tags).
- **Contrôle des frames preview avant tout rendu complet** (étape 5).
- **Une seule idée par épisode** : une série de données, un record final.

## Direction artistique retenue (2026-11-08) — « A · Pixel classique », en système
- Base `POP_STYLE=v1` (la plus lisible). Couche art 180×320 agrandie, couche texte 360×640, police VT323.
- **Cadre fixe** d'un épisode à l'autre : HUD en haut (`v2.panel` : titre de la période, valeur courante, sous-valeur), bannière d'événement au centre, **frise / graphe en bas** (courbe de la donnée, échelle log si elle explose).
- **Scène centrale selon le sujet** : carte/globe (pop4), vue de côté (altitude, profondeur), microscope (cellule, atome), orbites (espace).
- **Palette selon le thème**, définie DANS le module de l'épisode (constantes de couleur locales, pas dans v2.py) :
  néon (`POP_STYLE=neon`) pour espace/tech · ambre pour records/histoire · rouge ciné (`POP_STYLE=cine`) pour catastrophes · vert bio pour le vivant.
- Écran qui bouge dès la 1re seconde ; l'accroche (titre + première note) avant 1,5 s ; le « moment » (record, basculement) annoncé visuellement.

## Son retenu (2026-11-08) — « A · Chiptune 8-bit programmé »
- `pi_audio.py` lit la liste d'événements du module (`MOD=<module>`). Rien d'externe, pas de voix.
- (ancien, remplacé le 23/11) hauteur selon log(valeur) → donnait des sirènes sur les courbes lisses. Désormais : boucle fixe, la valeur choisit un degré dans l'accord en cours (1,5 octave max), les courbes continues pilotent la densité et les couches, arpège sur le record.
- Les événements se resserrent vers la fin : la musique accélère avec la donnée.
- Variante de timbre possible selon le thème (ex. marimba pour le vivant), à valider épisode par épisode.
- Musique : adaptée au sujet (sombre pour une guerre, haut BPM pour la vitesse…). Règle OBLIGATOIRE : `studio/beepmelody/music/README.md`, section « RULE (2026-11-23) — MUSICALITY FIRST » (boucle fixe, données calées sur la grille, la donnée choisit un degré dans l'accord, courbe = arrangement, les 4 temps écrits avant de produire, un élément musical propre au sujet). Au CONTRÔLE avant rendu, écoute le passage le plus chargé : s'il y a une sirène, un glissando ou un aigu strident, ce n'est pas fini.

## Structure d'un épisode (≈ 64–70 s)
| Temps | Bloc | Contenu |
|---|---|---|
| 0–4 s | intro | Titre-anomalie à l'écran (« THE SKY HAS A CEILING »), première note immédiatement, légende du code (« EVERY BEEP = A NEW RECORD ») |
| 4–50 s | 4 à 7 scènes | Les périodes de la donnée ; chaque événement = note + flash/étiquette ; HUD qui défile ; 2–4 bannières sur les jalons qui surprennent |
| 50–60 s | climax | Les événements se resserrent, montée, record final + arpège + bannière en gros |
| 60–68 s | outro | Valeur finale, source en petit (« DATA: FAI, NASA »), fondu |

## Faire un épisode avec ce moteur
1. **Choisir l'épisode de référence** (champ `new_episode` de FORMATS.json) :
   - série dans le temps sur une carte → copier `pop4.py` (meilleure référence, HUD + graphe + bannières + caméra) ;
   - suite de nombres / chiffres → copier `pi.py` (contient aussi le moteur FX/glitch partagé : ne pas le modifier, l'importer).
   Pour une scène qui n'est pas une carte (vue de côté, microscope…), partir de `pop4.py` et remplacer seulement les fonctions de scène (`SCENEFN`), en gardant `v2.compose`, `panel`, le graphe et la mécanique `EV/ev()`.
2. **Copier** dans `studio/beepmelody/episodes/<ep>.py` (ex. `altitude.py`). En tête du module, remplacer le `sys.path.insert` par le chemin du moteur :
   ```python
   ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "this-melody-is", "engine")
   sys.path.insert(0, ENGINE)
   ```
   et charger les fichiers (geo, CSV) par chemin absolu depuis `__file__`.
3. **Données** : `studio/beepmelody/episodes/<ep>.csv`, colonnes au minimum `date,value,label,source_url`. Remplacer le chargeur de données et la liste d'événements (`SC`, `EVENTS`, `build()`), changer `TITLES`, `SCALE`, palette.
4. **Infos de contrôle** : `python3 <ep>.py info out` → durée totale et nombre d'événements par type. Ajuster `SHORTD` pour tomber dans 62–75 s.
5. **CONTRÔLE avant rendu (obligatoire)** : `python3 <ep>.py preview out <scène>:<s> …` aux moments chargés (intro, chaque bannière, climax, record, outro). Lire les PNG et vérifier :
   - chiffres affichés = CSV = sources (valeur, unité SI + US, date) ;
   - sens des axes et de la courbe (le haut = plus grand ; échelle log annoncée « (LOG) ») ;
   - lisibilité : rien de coupé, pas de chevauchement HUD/bannière/graphe, texte lisible en petit (téléphone) ;
   - aucun mot sur l'IA ou la fabrication.
6. **Rendu** (depuis le dossier du moteur, pour que `pi_audio` trouve le module) :
   ```bash
   cd studio/this-melody-is/engine
   EP=../../beepmelody/episodes; OUT=$EP/out_<ep>
   export PYTHONPATH=$EP POP_STYLE=v1 PI_FX=0.8
   MOD=<ep> python3 pi_audio.py $OUT/music.wav
   python3 $EP/<ep>.py render $OUT
   python3 $EP/<ep>.py final $OUT <ep>.mp4
   ```
7. **Vérifier le MP4** : `ffprobe` (durée 62–75 s, piste audio), planche contact `ffmpeg -i x.mp4 -vf fps=1/4,scale=270:-1,tile=6x3 sheet.png`, l'écouter : chaque flash a sa note.
8. **Outbox** : copier le MP4 (+ `music.wav`, module, CSV) dans `outbox/beepmelody/YYYY-MM-DD_<sujet>/`, stems pour l'onglet Montage :
   `python3 tools/stems.py make --video <final.mp4> --track music=<out>/music.wav --out outbox/beepmelody/<dossier>/stems`. Commit, push (pas les dossiers `out_*`).
9. **Validation (obligatoire)** : carte dans le Control Room (`channel:"beepmelody"`) avec vidéo, durée, sources, contrôle effectué, textes par plateforme écrits par **Bip** (voir PERSONA.md), chaque légende finissant par une question (pas de commentaire épinglé depuis le 10 nov.). Notification push. **Attendre le « go ».**
10. Publication et journal : seulement après le « go », par la tâche de publication de la chaîne (à brancher, voir README.md).

## Retravail (bouton « À retravailler » du Control Room) — PHASE R

Message reçu : « RETRAVAIL (PHASE R) : Guillaume a cliqué « À corriger » / « À retravailler » sur l'épisode <slug> … Sa remarque : … ».
- On retravaille **le même épisode** (même idée, même slug, même dossier outbox). Jamais de carte `choose_topic`, jamais d'autres sujets proposés, jamais « en banque ».
- Le brouillon porte `drafts/<slug>.rework = {note, asked_at, request, done:false}` : il ne doit être ni planifié ni publié tant que `done` est false (le Planner l'ignore).
- Remarque sur le **fond** (sujet, angle, pas assez de données/stats, musique pas intéressante) : reprendre le co-pilote à l'étape concernée (1 = angle/données, 2 = ambiance, 3 = visuel) avec une carte `decision` qui propose 3 nouvelles pistes **pour cette même idée**, en tenant compte de la remarque mot pour mot.
- Retouche **simple** (texte, timing, une valeur) : corriger directement, re-rendre.
- À la fin : nouvelle carte `validate_video` (même slug), `rework.done = true`, `rework.done_at`.

## Couverture (obligatoire, Guillaume 14 nov.)
Les vidéos BeepMelody démarrent sur un écran vide : sans couverture, la grille du profil (Instagram, TikTok, Facebook) n'affiche
que des cases blanches ou noires. Après le rendu final et AVANT l'outbox, poser la couverture (1re image de la vidéo = image clé
+ titre en gros, invisible au visionnage : 1/30 s) :
`python3 tools/cover.py apply --video <mp4 final> --title "<titre court en anglais, ≤ 6 mots si possible>" [--at 0.7]`
(--at = moment de l'image de fond : 0.7 par défaut ; choisir un moment où la scène est bien remplie). Regarder le .cover.jpg produit
(titre lisible, rien de coupé dans le centre 3:4), le garder dans l'outbox à côté du MP4.

## Sources de données acceptées
Organismes et bases citables : FAI (records aériens), NASA, ESA, USGS, NOAA, ONU (WPP), OMS, Our World in Data (avec la source primaire), Banque mondiale, publications scientifiques (DOI). Wikipedia sert à trouver la source primaire, pas comme source finale.

## Partition pour l'Atelier musique (obligatoire, après le rendu final — Guillaume, 1er déc. 2026)
Chaque nouvel épisode publie sa partition exacte dans l'Atelier musique (Control Room › Créer › Atelier, onglet Vidéos) :
1. Depuis `studio/beepmelody/episodes/` : `python3 dump_events.py <module> "<titre anglais>" <outbox>/score.json`
   (le module doit exposer EV ; START/DUR/NAMES et BEAT sont lus s'ils existent).
   **La partition doit sonner comme la vidéo** (2 déc., top_dog muet dans l'Atelier) :
   - tout ce qui est synthétisé hors de EV (batterie, basse, nappes, fills dans render_audio) doit être réécrit en événements Atelier par `atelier_events()` -> [(t, kind, {m, d, v, ch})] ;
   - les timbres propres à l'épisode sont traduits par `ATELIER_KIND = {timbre_episode: timbre_atelier}` ;
     timbres Atelier : keys pad bass kick boom snare hat ohat crash riser arp tick heart mallet bell lead horn harpsi epiano accordion ;
   - `ATELIER_SECS = [(nom, t0, t1)]` donne des sections lisibles (sinon START/DUR/NAMES) ;
   - vérifie avec un compteur des kinds que kick/bass sont présents si la vidéo a une batterie. Exemple complet : top_dog.py.
2. Envoie `<outbox>/score.json` en asset de l'appli (Artifact, action publish, url = l'appli, asset: true, file_path — un fichier JSON part seul dans son appel).
   La vidéo d'aperçu est le `stems/preview/proxy.mp4` déjà envoyé pour la Banque (réutilise son url).
3. Écris `atelier_videos/<slug>` = {title, channel:"BeepMelody", kind:"short"|"format long", json:"/_blob/…", video:"/_blob/…", duration, at:<UTC ISO>}.
Si une étape échoue, continue la production et signale-le dans le body de la carte de validation.

## Partir de la musique (Guillaume, 2 déc. 2026) — message avec « PARTIR DE LA MUSIQUE »
D'habitude la donnée fait la musique. Ici c'est l'inverse : un morceau de Guillaume (Atelier musique) sert de **squelette**,
et on cherche une vraie donnée dont la courbe épouse l'arc du morceau. La musique n'est pas verrouillée : c'est une inspiration.
- **Squelette gardé** : tempo, tonalité, grille d'accords, sections (intro / montée / drop / fin), instruments et batterie du morceau,
  rendus avec le synthé exact de l'Atelier. **La mélodie est rejouée par la donnée** : 1 note = 1 événement, valeur haute = note haute,
  le rythme du motif reste. Les drops du morceau = les moments forts de la donnée.
- **Outil** : `node tools/render_score.js --score <score.json> --data <data.json> --wav music.wav --events events.json`
  (lis son en-tête). Sans `--data`, il donne le nombre de notes de mélodie par section : c'est le gabarit à remplir.
  data.json = {values:[…], sections:[[i0,i1],…]} ; `sections` aligne chaque tranche de donnée sur une section du morceau
  (ex. la pointe du matin sur le drop). Vise 1 note = 1 événement : choisis la résolution de la donnée (heure, quart d'heure,
  mois…) ou raccourcis / allonge une section de 4 mesures dans une copie du score ; un léger rééchantillonnage reste acceptable
  si la carte le dit. Le rendu prend environ 1 min 30 ; music.wav sert de piste musicale (loudnorm -14 LUFS comme d'habitude).
- **Vidéo** : events.json donne l'heure de chaque note et l'indice `i` de la donnée qu'elle joue : le visuel se cale dessus
  (chaque note = un point qui s'allume, comme d'habitude). Sections du morceau = scènes. Durée 62–75 s.
- **Partition Atelier** : events.json est déjà au format de la section précédente (atelier_videos/<slug>).
- **Mode co-pilote par défaut** pour ces épisodes : étape 1 = la donnée et le découpage (quelle tranche sur quel drop, gabarit vs
  nombre d'événements, 2 sources) ; étape 2 = « comment ta musique joue la donnée » : 2 extraits de 8 s rendus avec render_score
  (ex. mélodie sur toute la tessiture vs resserrée, ou deux alignements différents des drops) ; étape 3 = visuels ; puis validation.
- Morceaux de départ rangés dans `studio/beepmelody/music_first/` (midi.json = 75 s, 4 sections ; midi-suite-courte.json = 73 s,
  2 drops). Un morceau absent de ce dossier : relis la bibliothèque data/users/… n'est PAS lisible par les tâches ; demande à
  Guillaume d'exporter la partition (.json) ou utilise ceux du dossier.
