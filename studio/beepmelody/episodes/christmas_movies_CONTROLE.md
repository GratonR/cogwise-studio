# christmas-movies — contrôle (PHASE B autonome, 7 déc. 2026)

Sujet choisi par Guillaume en réunion de Rédac (redac_meetings/2026-12-06-1649, point p15) : « Every Christmas movie ever made, by year ».

## Données (christmas_movies.csv, 85 années, 1938 → 2022)
- Série = titres IMDb (film, vidéo, téléfilm) contenant « Christmas » / « Xmas », ≥ 10 votes, par année de sortie.
  Source 1 : IMDb non-commercial datasets via TidyTuesday 2023-12-12 (holiday_movies.csv, colonne christmas = TRUE).
- Recomptage indépendant depuis les fichiers IMDb du 7 déc. 2026 (title.basics + title.ratings, même filtre) : colonne
  imdb_2026_recount. Même forme, même pic en 2021 (177 aujourd'hui contre 158 dans l'instantané de déc. 2023 : les vieux titres
  ont gagné des votes) ; écart de 0 à +19 par an. L'écran garde l'instantané TidyTuesday (source citée).
- 2e source hors IMDb (l'essor après 2010) :
  - M. Pugliese, « Christmas keeps upping the movies game » (27 déc. 2022), base TMDB, mot-clé christmas : hausse continue jusqu'en 2022 ;
  - BBC (9 déc. 2021, repris par Graphic Online et NME) : « more than 200 » films avec Christmas dans le titre listés pour 2021,
    « doubled since 2016 », « four times more than in 2011 » ;
  - Bloomberg via Business Insider (20 déc. 2022) : Hallmark 23 (2020) → 31 (2021) → 40 (2022) films de fêtes.
- 2023 incomplet dans l'instantané (94) : la série s'arrête en 2022, comme demandé.
- Le titre public ne dit pas « every Christmas movie ever made » au sens strict : l'écran précise « MOVIES WITH CHRISTMAS IN THE TITLE ·
  IMDB (10+ VOTES) » et la source en fin de vidéo.

## Chiffres affichés = CSV (asserts dans le module)
- 1938 : 1 (A Christmas Carol) ✔ · années à 0 : 1939, 1941, 1942, 1946, 1948, 1952, 1953, 1956, 1957, 1960 (dernière) ✔
- 1947 : 5, dont 2 « A Christmas Carol » (film + téléfilm) ✔
- 1977 : 13, les 13 sont des téléfilms ✔ · 1989 : 10 → 6 ✔ · 1995 : 19 dont 11 en vidéo ✔ · 2010 : 37 → 29 ✔ · 2011 : 47 ✔
- 2018 : 117, première année > 100 (2017 : 95), toutes les années suivantes > 100 ✔
- 2020 : 155 > 2 × 70 (2016) ✔ · 2021 : 158 = record, 158/52 = 3,04 → « 3 A WEEK » ✔ · 2022 : 154 ✔
- 1938-1985 cumulé : 155 < 158 (2021 seule) ✔ · total 1938-2022 : 1 835 ✔ (compteur final 1,835)
- Pas d'unité physique : la règle SI/US ne s'applique pas.

## Frames relues
Preview : 1,2 · 3,2 · 10,0 · 19,0 · 31,0 · 38,6 · 43,0 · 53,3 · 54,3 · 59,0 · 60,3 · 60,9 · 61,1 · 62,5 · 66,0. Corrigé : l'étoile était
cachée par la bannière du record (sapin descendu de 10 px, étoile agrandie au record). Graphe en barres linéaire, le haut = plus de films,
repères 1938 / 1977 / 2021. Rien de coupé, pas de chevauchement HUD/bannière/graphe. Aucun mot sur l'IA ou la fabrication.
Planche contact du MP4 final relue (1 image / 4 s). Couverture : image du record + « 1 Christmas movie in 1938. Then this ».

## Musique (christmas_movies_audio.py)
loop: C–E7–F–Fm 86 BPM (le iv mineur « de Noël ») · donnée → degré dans l'accord (log du nombre, 1,5 octave, boîte à musique) ·
nombre → densité (0 à 3 doubles-croches en plus) · années vides = silence sur le temps · courbe → arrangement (grelots + basse pizz 1977,
batterie balais + basse 1991, grelots en doubles-croches + claps 2011) · cassures 1989 et 2010 (batterie coupée, La bémol grave) ·
drop : 2021 record = crash + arpège Do majeur 2 octaves + étoile. Note la plus aiguë : E6 (88), pas de glissando. -13,8 LUFS, crête -1,4 dBTP.

## Rendu
1080×1920, 30 i/s, ffprobe 67,44 s (dans 62–75 s ; 1 année = 1 temps à 86 BPM, rien retiré).
