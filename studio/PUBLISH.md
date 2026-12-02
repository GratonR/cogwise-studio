# Publication — règles communes à toutes les chaînes

Une seule source pour les règles de publication (Guillaume, 1er déc. 2026 : « écrire une règle une fois pour toutes les chaînes »).
Les prompts des tâches de chaîne ne gardent que le routage et leurs paramètres ; la méthode est ici. Changer une règle = modifier ce fichier.

## Paramètres par chaîne (donnés par le prompt de la tâche)
| | Cogwise | BeepMelody |
|---|---|---|
| `CH` | `cogwise` | `beepmelody` |
| clés | `$W/keys.env` + jeton `$W/yt_token.txt` | `$W/keys.env` + `$W/chan_keys.txt` |
| options publish | `--chan-keys $W/keys.env --yt-refresh $W/yt_token.txt --yt-category 27` | `--chan-keys $W/chan_keys.txt --yt-category 28` |
| voix des textes | Cog (`kit/PERSONA.md`) | Bip (`studio/beepmelody/PERSONA.md`) |

Base : appli Control Room https://claude.ai/artifact/6MUbJ86EfLYRWmqAkNgZmp (outil ArtifactData). Écriture sur un doc existant = `if_version`.

## C — Publier un short validé
1. **Go** : une carte requests/blocked-<slug> en "done" est de l'historique (un nouveau clic l'a fermée) : ne la relis pas, elle ne change rien au go. Vérifie-le dans la base avant tout (requests/validate-<slug> ou requests/slot-… avec answer contenant « go » ou status "done", OU drafts/<slug>.slot_ok == true ou go_at présent, OU le message cite le clic). Sans trace de go, ou si drafts/<slug>.rework.done == false : ne publie pas, crée une carte et arrête-toi. Si episodes/<slug> existe déjà avec des liens : ne republie rien (voir P pour une plateforme manquante).
2. **Verrou** : relis drafts/<slug> avec sa version. publishing_at de moins de 45 min = une autre session publie : termine en une phrase. Sinon écris publishing_at = maintenant (UTC ISO, if_version ; conflit = relis et recommence).
3. **Script** (une seule commande, ne refais pas les appels à la main) : `git clone --depth 1 https://github.com/GratonR/cogwise-studio $W/cw` ; data de drafts/<slug> → `$W/draft.json` ; puis
   `python3 -I $W/cw/tools/publish.py --draft $W/draft.json --shared $W/keys.env <options publish> --out $W/result.json`.
   Supprime les fichiers de clés ensuite. Si TOUTES les plateformes échouent : retire publishing_at, carte blocker, Fin.
4. **Résultat** (`$W/result.json` : links, errors) :
   - episodes/<slug> = {channel:CH, date, slug, titre, yt_title, court, categorie, links (+ video), sources, duree_s, slot, mode, pitch_id?, script? (Cogwise), data_csv? (BeepMelody),
     **pub: {at:<UTC ISO>, ok:[plateformes publiées], errors:{plateforme: erreur courte}}**}.
   - Pour chaque plateforme en erreur : carte requests/"manual-<slug>-<plateforme>" {channel:CH, type:"blocker", status:"open", title:"<Plateforme> à publier à la main · <court>", body:<erreur courte + légende à coller>, link:<URL raw>, link_label:"Télécharger la vidéo"}.
   - Idée → "fait", demandes validate/slot du slug → "done".
   - **drafts/<slug> n'est plus supprimé** : écris archived:true, published_at (il sert à la republication P).
   - Images clés : `python3 tools/keyframes.py outbox/<chaîne>/YYYY-MM-DD_<slug>`, .jpg en asset de l'appli, keyframes:"/_blob/…" dans episodes/<slug> (si l'envoi échoue, continue).
5. **Repost** (drafts/<slug>.repost_of) : pas d'episodes/<slug> ; mets à jour episodes/<repost_of> : links_repost = {anciens + plateforme: lien}, reposts = [anciens + {platform, at, link, slot}] (objets entiers). Demandes slot → "done", draft archivé.
6. Ne lance aucune autre tâche. Notifie un bilan court. Fin.

## L — Publier (programmer) un format long
Méthode : section « Publier (programmer) un format long » de `kit/longform/README.md` (script `tools/publish_long.py`).
En plus : écris `pub: {at, ok:[…], errors:{…}}` dans longform/<id> comme pour un short.

## P — Republier sur une plateforme seulement (bouton « Republier sur X » du Control Room)
Message : « REPUBLIER <plateforme> SEULEMENT · <slug> » (short) ou « REPUBLIER <plateforme> SEULEMENT · longform/<id> » (format long). C'est le go de Guillaume pour cette plateforme uniquement.
- **Short** : relis episodes/<slug> ; si links.<plateforme> existe déjà, ne fais rien (une phrase). Sinon relis drafts/<slug> (archivé) ; s'il n'existe plus, reconstruis le draft minimal depuis episodes/<slug> et la carte manual-<slug>-<plateforme> (légende). Écris `platforms:["<plateforme>"]` dans $W/draft.json et lance la commande de C.3. Fusionne le lien dans episodes/<slug>.links (objet entier), mets à jour pub.ok / pub.errors, passe manual-<slug>-<plateforme> en "done" si c'est publié, sinon mets à jour son body avec la nouvelle erreur.
- **Format long** : `python3 -I $W/cw/tools/publish_long.py … --platforms <plateforme>` (le script saute ce qui est déjà fait) ; heure = maintenant + 25 min si pub_at est passé. Mets à jour links, pub_ids, pub.
- Une seule plateforme, rien d'autre. Notifie le résultat. Fin.
