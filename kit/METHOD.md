---
name: cogwise-daily-short
description: Produire et publier un short explicatif Cogwise (« how things work », anglais, DA manuel vintage) de A à Z — sujet, script, animation, voix ElevenLabs, montage, validation dans le Control Room, publication par API (YouTube, Meta) et Buffer (TikTok, Instagram, X). Utiliser pour la tâche quotidienne Cogwise ou dès qu'on demande « un nouvel épisode Cogwise ».
---

# Cogwise — routine d'un épisode

Cogwise = chaîne anglophone de shorts « how things work ». Une vidéo = un objet du quotidien expliqué
en coupe, style manuel vintage (papier crème, encre, rouge/moutarde/bleu-vert), voix off locale (Chatterbox sur le PC de Guillaume ; ElevenLabs « Jesse » en secours),
sous-titres incrustés, 3 bruitages réels (`kit/cogwise/sfx/` : trait de crayon, souffle doux, marimba de fin), carte de fin hibou + wordmark COGWISE « HOW THINGS WORK ».

La tâche planifiée « Cogwise daily short » pilote tout (phases A → D) ; ses consignes priment sur ce fichier.
Ce fichier décrit le métier : comment bien faire un épisode.

**Règles non négociables**
- **Rythme : c'est le créateur qui décide.** Sujets variés, jamais de doublon.
- **Jamais de publication sans le « go »** donné dans le Control Room (carte « Vidéo à valider »).
- **Durée finale : cible 63–70 s, jamais sous 62 s, plafond 75 s** (décision du créateur, 2026-11-08, qui remplace « sous 60 s » du 06/11). Raison : le programme de rémunération TikTok (Creator Rewards) ne paie que les vidéos de plus d'une minute ; 62 s laisse une marge contre les ré-encodages qui rognent quelques images. Trop court → on ajoute un beat (un détail, une conséquence), trop long → on coupe du texte ; jamais on n'accélère ni ne ralentit la voix. Un format long (3–5 min, un appareil entier composant par composant) viendra plus tard, à part.
- **Exactitude** : chaque affirmation technique vérifiée sur ≥ 2 sources fiables avant d'écrire le script.
- **Contrôle physique du dessin** avant tout rendu final (voir étape 5).
- **Aucune mention d'IA** dans les titres, descriptions, légendes, hashtags ou tags (ni « AI voice », ni #AIvoice).
- **Unités : toujours le système international (°C, mètres, kg, km/h…) suivi de l'équivalent américain** (°F, pieds, livres, mph), dans la voix off (« minus eighteen Celsius, zero Fahrenheit ») comme à l'écran (« -18 °C · 0 °F »). Ne jamais dire « degrees » sans préciser l'échelle (demande du créateur, 2026-11-06).
- **Ne pas surcharger** l'image : un seul objet en coupe, 1–2 accessoires de décor max, pas de personnage.

## Où sont les choses
| Quoi | Où |
|---|---|
| Kit de rendu (code), épisodes, outbox vidéos | Repo GitHub `cogwise-studio` — `add_repo` puis `git clone` |
| Pilotage, demandes, épisodes, stats, commentaires | Appli « Cogwise Control Room » (base via l'outil ArtifactData) |
| Clés API (Buffer, YouTube, Meta…) et jeton YouTube | Google Drive Cogwise, dossier `Cogwise/config` (lire avec le connecteur Drive, ne JAMAIS committer ni afficher) |
| Clé ElevenLabs + voice_id | Drive : `Cogwise/config/elevenLabsCredentials.txt` → `/tmp/cogwise_config.json` (hors repo) |
| Publication | API YouTube Data (vidéo), API Graph Meta (Reel Facebook), API Buffer (TikTok, Instagram, X) |

Réseau : les domaines des API (ElevenLabs, Google, Meta, Buffer) doivent être autorisés dans Paramètres > Capacités ; GitHub est joignable par défaut.

## Étapes

### 0. Préparer l'atelier (2 min)
1. `add_repo` cogwise-studio (accès push), cloner, `pip install --break-system-packages -r requirements.txt`.
2. Lire les collections `episodes` et `ideas` du Control Room (anti-doublon) et écrire la config ElevenLabs dans `/tmp/cogwise_config.json`.
3. Si un élément manque (connecteur, clé, repo), continuer tout ce qui est possible et créer une carte « Blocage » dans le Control Room.

### 1. Choisir le sujet
- Proposé dans le Control Room, choisi par le créateur.
- Un mécanisme du quotidien qu'on peut montrer **dans une seule vue en coupe** : électroménager (regard de technicien de terrain), maison, véhicule, corps humain simple, infrastructure (chasse d'eau, serrure, micro-ondes, lave-vaisselle, frein à disque, ampoule LED, stylo bille, ascenseur, thermos, cocotte-minute…).
- Critère : « je l'utilise tous les jours mais je ne sais pas comment ça marche » + un moment « ah ! » (fait surprenant).

### 2. Vérifier les faits
WebSearch sur 2–3 sources fiables (fabricants, encyclopédies, sites techniques). Noter les URLs dans `META['sources']`.
Simplifier sans dire faux ; mention « Simplified educational model » déjà incrustée. Employer le vrai terme quand il existe (ex. « compressed air », pas seulement « squeezed air »).

### 3. Écrire le script (anglais)
- **10 à 12 beats, 145–165 mots au total** (débit réel de Jesse ≈ 2,5 mots/s → 58–66 s de voix + la fin). Une phrase courte par beat (8–14 mots). Toujours UNE seule idée : la minute en plus sert à montrer le mécanisme plus en détail (un plan de plus sur la pièce clé, une conséquence concrète), pas à empiler un deuxième sujet. La règle des 10 premières secondes reste la même.
- **Monter d'un cran d'abstraction** : un seul principe + 3 pièces maximum, le reste saute. Mieux vaut un mécanisme bien compris que cinq survolés. Chaque mot technique est soit expliqué en 4–5 mots, soit remplacé.
- **Les 10 premières secondes décident** : sur nos courbes YouTube, ~30 % des spectateurs partent avant 8 s et la moitié avant ~16 s. L'image doit bouger dès la 1re seconde (pas d'écran posé), l'accroche tient en une phrase, et le « secret » arrive avant 8 s.
- **Ne jamais accélérer la voix pour tenir la durée** : couper des mots. Au-delà de ~2,7 mots/s le débit est jugé trop rapide (retour du créateur sur l'ISS, 2026-11-05).
- **L'accroche (3 premières secondes) compte plus que tout** : la rétention chute au début. Paradoxe, chiffre choc ou question qui pique.
- **Une seule idée par épisode** (prospection du 8 nov. : les shorts qui percent n'ont qu'une révélation). Pas d'empilement Newton + Bernoulli + décrochage : on choisit LA chose surprenante et on la montre. Pas de « tip » final dans la vidéo : le détail en plus va dans le commentaire épinglé.
- **Titre et première phrase en anomalie / surprise**, jamais « How does X work? » : « Why your fridge has a hot back », « Your toilet has a hidden tube », « Why a Humvee has no ignition key ». La réponse visuelle apparaît à l'écran avant la 2e seconde. Le script doit tenir la promesse du titre (pas de clickbait).
- Série possible : « How you accidentally invented X » (le spectateur résout les problèmes jusqu'à l'invention), condensée en 63–70 s.
- Structure courte : accroche (≤ 3 s) → « the secret » (avant 8 s) → principe (carte) → 2–3 parties numérotées « 1 · PART » dans l'ordre du flux → 1 fait surprenant → récap « X = Y » → (outro automatique). La boucle/sécurité ne reste que si c'est le cœur du sujet.
- Ton : simple, vivant, tutoiement implicite (« your fridge »), zéro jargon non expliqué.
- Titres de beat EN MAJUSCULES courts ; 2 beats avec `card` (encart zoom) maximum, sans titre (l'encart a le sien).

### 4. Coder l'épisode `episodes/<slug>.py`
Copier le patron de `episodes/fridge.py` et `README.md` :
- `META` (slug, title YouTube ≤ 90 car. avec 1 emoji, description 2 lignes + hashtags, hashtags, sources).
- `draw_set(ctx)` : décor minimal (`window()`, `counter()` ou rien).
- Un dessin principal en coupe dans la zone y 300–1500, x ~250–900, animé par `state(t)` (fenêtres `win(t, a, b)` calées sur les débuts de beats = somme des `dur`).
- Étiquettes `tag()` numérotées + `highlight()` sur la partie expliquée ; flèches `wavy_arrow` pour chaleur/énergie/flux ; particules le long d'un chemin pour les fluides.
- `CARDS` (3–4) : `card_frame(...)` puis un mini-schéma animé lisible en 2 s.
- `SFX` : `pop` à chaque nouvelle étiquette, `click` pour un interrupteur (les deux → trait de crayon). Les encarts et la fin ont leur son automatiquement. `sizzle` et `HUM` sont ignorés en mode `samples` (par défaut ; `COGWISE_SFX=off` = voix seule).

### 5. Regarder avant de rendre — CONTRÔLE PHYSIQUE (obligatoire)
`python -m cogwise.run stills episodes/<slug>.py /tmp/stills <t…>` aux moments les plus chargés (chaque carte, chaque étiquette, récap, fin). Lire les PNG et vérifier, point par point, que le dessin dit la même chose que le script :
- sens du flux (d'où vient l'air, l'eau, le courant) ;
- sens des rotations et **signe des angles — repère écran, y vers le bas** (une aile a déjà été publiée nez vers le bas par erreur de signe) ;
- quelle face est en haut, ordre des pièces, flèches de force dans le bon sens, étiquettes au bon endroit ;
- puis la mise en page : chevauchements, textes coupés, zones.
Corriger et recommencer jusqu'à propre.

### 6. Voix + montage — VOIX LOCALE d'abord (Guillaume, 12 nov.)
La voix est générée sur le PC de Guillaume (RTX 5080, Chatterbox, voix « Michael équilibré » choisie le 15 nov. : référence am_michael, expressivité 0,5, guidage 0,5, pause 0,4 s — envoyée avec chaque job par tools/voice_queue.py ; ne pas la changer sans demande de Guillaume) par l'atelier voix,
via la file GitHub `voice-queue` (voir `tools/voice_queue.py`). ElevenLabs n'est plus qu'un secours.
1. Dès que le script est final : `python3 tools/voice_queue.py send kit/episodes/<slug>.py` (racine du repo) → id du job ;
   note-le dans `drafts/<slug>.voice_job`. Le PC génère ~1 s de calcul par seconde de voix.
2. Pendant ce temps : contrôle physique du dessin (étape 5).
3. `python3 tools/voice_queue.py wait <id> $W/voix --timeout 900` → `$W/voix/voice.mp3` + `$W/voix/starts.json`, puis
   `python -m cogwise.run build episodes/<slug>.py out/ --voice $W/voix/voice.mp3 --starts $W/voix/starts.json`
   (les débuts de beats viennent de l'atelier : chaque beat démarre pile sur sa phrase). Si le script change après l'envoi : nouveau job.
4. Code 2 (PC éteint / atelier arrêté) → SECOURS : quota ElevenLabs (`GET /v1/user/subscription`, limit − count) ≥ 1,3 × caractères du script
   → `build … --tts /tmp/cogwise_config.json` (voix « Jesse ») et le signaler dans la carte de validation ; sinon carte blocker
   « Allume l'atelier voix » avec un champ `resume` (texte de relance) et arrêt : le job reste dans la file et sera traité dès que le PC tourne.
Si la durée sort de 62–75 s : ajouter ou retirer un beat (ou raccourcir des phrases), renvoyer un job, et relancer.

### 7. Vérifier
- Planche contact du MP4 final (ffmpeg `fps=1/4,tile`), la lire : sous-titres = voix, rien de coupé, carte de fin présente.
- Durée conforme, son présent (`ffprobe`), faits conformes aux sources.

### 7 bis. Contrôle qualité AVANT la carte (Guillaume, 30/11 — 28 % des vidéos repartaient en retouche)
Deux passes, toutes deux obligatoires, dans cet ordre, après le build et avant l'outbox :

**A. Mesures automatiques** : `python3 tools/qc.py <dossier rendu> --json $W/qc.json`
(le dossier doit contenir `<slug>.srt`, `<slug>_meta.json`, `<slug>_voice.mp3`). Il mesure : durée 62–75 s, débit 2,15–2,75 mots/s,
silences de plus de 1,1 s entre deux phrases, part de mots pleins nouveaux (répétitions), phrases trop proches,
volume de la voix d'une phrase à l'autre (instabilité), et liste les chiffres dits à voix haute.
- Code de sortie 1 (point BLOQUANT) : corriger (couper/ajouter un beat, nouveau job de voix) et relancer qc.py. Une seule boucle ; si ça bloque encore, envoyer quand même la carte en le disant.
- Les « remarques » ne bloquent pas : les corriger si c'est facile, sinon les recopier dans la carte.
- Calage (30/11, sur les 45 vidéos publiées) : ces mesures attrapent la durée, le débit, les trous et la voix. Elles ne savent PAS juger
  « trop lent / pas assez d'infos » : la bouche d'incendie refusée et la version validée ont le même débit. D'où la passe B.

**B. Relecture « comme Guillaume »** (toi, avec la planche contact et le script) : réponds par écrit, beat par beat :
1. « Qu'est-ce que le spectateur apprend de NOUVEAU dans ce beat ? » Si la réponse est « rien » ou une reformulation : réécris le beat avec un fait concret (un chiffre, une pièce, une conséquence visible).
2. « Comprend-on de quoi on parle dans la 1re phrase, sans le titre ? » (reproche « ruban téflon » : on ne captait pas le sujet).
3. Chaque chiffre listé par qc.py : quelle source le donne ? Pas de source = on retire le chiffre (reproches « E15 Bosch pas vérifiable », toilettes d'avion).
4. Le dessin suit-il la voix à chaque beat (reproches Géminides, friteuse) ?
Ce que Guillaume a reproché le plus souvent (30 retouches) : rythme lent / pas assez d'infos / répétitif (5), visuels qui ne collent pas (5),
voix trop rapide ou instable (3), accroche pas claire (1), fait invérifiable (2), musique (6, Beep Melody).
**Dans la carte validate_video**, ajoute au body une ligne « Contrôle qualité : … » = la sortie de qc.py, puis « Relecture : » avec ce que tu as corrigé (ou « rien à corriger »). Écris aussi le JSON de qc.py dans `drafts/<slug>.qc`.

### 8. Outbox
Copier `out/` dans `outbox/cogwise/YYYY-MM-DD_<slug>/` + `episodes/<slug>.py`, commit, push.
URL publique de la vidéo : `https://raw.githubusercontent.com/<owner>/cogwise-studio/main/outbox/cogwise/YYYY-MM-DD_<slug>/<slug>.mp4`.

### 9. Validation (obligatoire)
Carte « Vidéo à valider » dans le Control Room : vidéo, durée, sources, contrôle du dessin, et les textes par plateforme
(YouTube titre + description + tags ; TikTok/Instagram/Facebook légende + 3–5 hashtags dont #howthingswork ; X ≤ 250 car.). Légendes écrites dans la voix de Cog, la persona de la chaîne : voir `kit/PERSONA.md`.
Plus le **commentaire épinglé** (YouTube, Instagram, Facebook) : 1–2 phrases de Cog, un détail ou une astuce qui n'est pas dans la vidéo, puis une question simple qui invite à répondre (ex. « Ever heard your starter click without turning? 🔧 »). Pas de demande d'abonnement. On remplace ainsi toute phrase d'appel en fin de vidéo (qui rallongerait).
Notification push + e-mail. Puis **attendre** le « go » (ou les corrections → reprendre l'étape concernée).

### 10. Publication (après « go » seulement)
- YouTube : API officielle, upload résumable, catégorie Education, « made for kids » = non, public.
- Facebook : Reel via l'API Graph de Meta.
- TikTok, Instagram (Reel), X : API Buffer.
Relever les liens publiés ; une plateforme en échec = une carte « Blocage », on continue avec les autres.

### 11. Journal
Écrire le document `episodes/<slug>` du Control Room : liens, sources, texte de la voix off (sert à répondre aux commentaires), durée, mode.
Message final court : liens publiés.

## Retravail (bouton « À retravailler » du Control Room) — PHASE R

Message reçu : « RETRAVAIL (PHASE R) : Guillaume a cliqué « À corriger » / « À retravailler » sur l'épisode <slug> … Sa remarque : … ».
- On retravaille **le même épisode** (même idée, même slug, même dossier outbox). Jamais de carte `choose_topic`, jamais d'autres sujets proposés, jamais « en banque ».
- Le brouillon porte `drafts/<slug>.rework = {note, asked_at, request, done:false}` : il ne doit être ni planifié ni publié tant que `done` est false (le Planner l'ignore).
- Remarque sur le **fond** (sujet, angle, pas assez de données/stats, musique pas intéressante) : reprendre le co-pilote à l'étape concernée (1 = angle/données, 2 = ambiance, 3 = visuel) avec une carte `decision` qui propose 3 nouvelles pistes **pour cette même idée**, en tenant compte de la remarque mot pour mot.
- Retouche **simple** (texte, timing, une valeur) : corriger directement, re-rendre.
- À la fin : nouvelle carte `validate_video` (même slug), `rework.done = true`, `rework.done_at`.
