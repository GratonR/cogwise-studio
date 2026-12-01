"""Publier (programmer) un épisode FORMAT LONG, toutes chaînes. Script déterministe : la tâche ne refait pas ces appels à la main.

Diffusion « yt16-all9 » (choix de Guillaume, 1er déc. 2026) :
  YouTube   : video   (16:9), vidéo longue, privée jusqu'à --at puis publique (publishAt), playlist de la série si connue
  Facebook  : video_v (9:16), Reel programmé (video_state SCHEDULED)
  Instagram : video_v, via Buffer à l'heure dite (l'API Meta ne programme pas les Reels)
  TikTok    : video_v, via Buffer à l'heure dite
  X         : video_x (< 2 min 20), via Buffer, légende avec le lien YouTube ({YT} est remplacé)

  python3 -I tools/publish_long.py --doc lf.json --shared keys.env --chan-keys chan_keys.txt --at 2026-12-05T19:00:00Z \
      [--yt-refresh fichier] [--yt-category 27|28] [--platforms youtube,facebook,instagram,tiktok,x] [--dry-run] --out result.json

lf.json = le champ data de longform/<id>, plus un objet « pub » écrit par la tâche avant l'appel :
  pub = {youtube: {title, description, tags[], playlist_id?}, captions: {facebook, instagram, tiktok, x}}
Le script est rejouable : YouTube garde anti-doublon (même titre), et une plateforme déjà présente dans doc.pub_ids est sautée.
"""
import argparse, json, os, sys, time, urllib.parse
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from publish import http, read_keys, short, buffer_q, fb_cta, add_to_playlist, G  # noqa: E402


def fetch(url):
    st, _, b = http(url, timeout=600)
    if st != 200 or not isinstance(b, bytes):
        raise RuntimeError(f"vidéo introuvable ({st}) : {url}")
    return b


def yt_auth(K):
    st, _, tok = http("https://oauth2.googleapis.com/token", {"client_id": K["YT_CLIENT_ID"], "client_secret": K["YT_CLIENT_SECRET"],
                                                             "refresh_token": K["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    if st != 200:
        raise RuntimeError(("autorisation YouTube à renouveler" if "invalid_grant" in str(tok) else "jeton YouTube refusé") + f" ({st})")
    return {"Authorization": "Bearer " + tok["access_token"]}


def youtube(d, K, at, res):
    auth = yt_auth(K); y = (d.get("pub") or {}).get("youtube") or {}
    title = (y.get("title") or d.get("yt_title") or d.get("titre"))[:100]
    st, _, ch = http("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true", headers=auth)
    try:
        up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        st, _, pl = http(f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=25&playlistId={up}", headers=auth)
        for it in (pl.get("items") or []) if isinstance(pl, dict) else []:
            if it["snippet"]["title"].strip().lower() == title.strip().lower():
                vid = it["snippet"]["resourceId"]["videoId"]
                res["links"]["youtube"] = "https://youtu.be/" + vid; res["ids"]["youtube"] = vid
                res["notes"].append("YouTube : déjà envoyée, pas de doublon"); return
    except Exception:
        pass
    video = fetch(d["video"])
    meta = {"snippet": {"title": title, "description": y.get("description", ""), "tags": y.get("tags", []),
                        "categoryId": str(y.get("categoryId") or K.get("YT_CATEGORY") or "28"), "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "private", "publishAt": at, "selfDeclaredMadeForKids": False}}
    st, h, b = http("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(),
                    {**auth, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(video))})
    loc = h.get("Location") or h.get("location")
    if not loc:
        raise RuntimeError(f"YouTube : session d'envoi refusée ({st}) {short(b)}")
    st, _, b = http(loc, video, {**auth, "Content-Type": "video/mp4"}, method="PUT", timeout=1800)
    if st not in (200, 201):
        raise RuntimeError(f"YouTube : envoi échoué ({st}) {short(b)}")
    vid = b["id"]; res["links"]["youtube"] = "https://youtu.be/" + vid; res["ids"]["youtube"] = vid
    res["notes"].append("YouTube : privée jusqu'à " + at + ", puis publique")
    if y.get("playlist_id"):
        body = {"snippet": {"playlistId": y["playlist_id"], "resourceId": {"kind": "youtube#video", "videoId": vid}}}
        for _ in range(3):
            st, _, _b = http("https://www.googleapis.com/youtube/v3/playlistItems?part=snippet", json.dumps(body).encode(), {**auth, "Content-Type": "application/json"})
            if st in (200, 201):
                res["notes"].append("Playlist : " + y["playlist_id"]); break
            time.sleep(4)
        else:
            res["notes"].append(f"Playlist {y['playlist_id']} : ajout refusé ({st})")
    else:
        add_to_playlist(d, auth, vid, res)


def facebook(d, K, at, res):
    T, P = K["FB_PAGE_TOKEN"], K["FB_PAGE_ID"]; video = fetch(d["video_v"])
    st, _, s = http(G + P + "/video_reels", {"upload_phase": "start", "access_token": T})
    if st != 200:
        raise RuntimeError(f"Facebook : démarrage refusé ({st}) {short(s)}")
    vid = s["video_id"]
    st, _, u = http(f"https://rupload.facebook.com/video-upload/v21.0/{vid}", video, {"Authorization": "OAuth " + T, "offset": "0", "file_size": str(len(video))})
    if st != 200:
        raise RuntimeError(f"Facebook : envoi échoué ({st}) {short(u)}")
    cap = fb_cta(d, ((d.get("pub") or {}).get("captions") or {}).get("facebook", ""))
    ts = int(datetime.fromisoformat(at.replace("Z", "+00:00")).timestamp())
    st, _, f = http(G + P + "/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "SCHEDULED", "scheduled_publish_time": str(ts),
                                            "description": cap, "access_token": T})
    if st != 200:
        raise RuntimeError(f"Facebook : programmation refusée ({st}) {short(f)}")
    res["links"]["facebook"] = "https://www.facebook.com/reel/" + vid; res["ids"]["facebook"] = vid
    res["notes"].append("Facebook : Reel programmé")


def buffer_sched(d, K, at, plats, res):
    org = K.get("BUFFER_ORG_ID") or buffer_q(K, "query { account { organizations { id } } }")["account"]["organizations"][0]["id"]
    chans = buffer_q(K, 'query($o: OrganizationId!){ channels(input:{organizationId:$o}) { id name service isDisconnected } }', {"o": org})["channels"]
    caps = (d.get("pub") or {}).get("captions") or {}; yt = res["links"].get("youtube") or ""
    want = {"instagram": "instagram", "tiktok": "tiktok", "x": "twitter"}
    src = {"instagram": d.get("video_v"), "tiktok": d.get("video_v"), "x": d.get("video_x") or d.get("video_v")}
    meta = {"tiktok": {"tiktok": {"title": (d.get("titre") or "")[:90]}}, "instagram": {"instagram": {"type": "reel", "shouldShareToFeed": True}}}
    M = ("mutation($input: CreatePostInput!){ createPost(input:$input){ __typename ... on PostActionSuccess { post { id status dueAt } } "
         "... on InvalidInputError { message } ... on LimitReachedError { message } ... on UnexpectedError { message } ... on UnauthorizedError { message } } }")
    for p in plats:
        if p not in want:
            continue
        c = next((c for c in chans if c["service"] == want[p]), None)
        if not c:
            res["errors"][p] = "pas de compte " + p + " dans Buffer"; continue
        if c.get("isDisconnected"):
            res["errors"][p] = "compte " + p + " déconnecté dans Buffer (à reconnecter)"; continue
        text = caps.get(p, "")
        if p == "x":
            if "{YT}" in text:
                text = text.replace("{YT}", yt)
            elif yt and yt not in text:
                text = (text.rstrip() + "\nFull version: " + yt).strip()
            if not yt:
                res["notes"].append("X : pas de lien YouTube (YouTube en échec ?)")
        inp = {"channelId": c["id"], "text": text, "mode": "customScheduled", "dueAt": at, "schedulingType": "automatic", "needsApproval": False,
               "assets": [{"video": {"url": src[p]}}]}
        if p in meta:
            inp["metadata"] = meta[p]
        try:
            r = buffer_q(K, M, {"input": inp})["createPost"]
        except Exception as e:
            res["errors"][p] = short(e); continue
        if r.get("__typename") != "PostActionSuccess":
            res["errors"][p] = r.get("message") or r.get("__typename"); continue
        res["ids"]["buffer_" + p] = r["post"]["id"]; res["links"].setdefault(p, "")
        res["notes"].append(f"{p} : programmé dans Buffer ({r['post'].get('dueAt') or at})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--doc", required=True); ap.add_argument("--shared", required=True); ap.add_argument("--chan-keys", required=True)
    ap.add_argument("--at", required=True, help="heure de sortie, UTC ISO (ex. 2026-12-05T19:00:00Z)")
    ap.add_argument("--out", required=True); ap.add_argument("--platforms", default="youtube,facebook,instagram,tiktok,x")
    ap.add_argument("--yt-refresh"); ap.add_argument("--yt-category"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    d = json.load(open(a.doc, encoding="utf-8")); d = d.get("data", d)
    K = {**read_keys(a.shared), **read_keys(a.chan_keys)}
    if a.yt_refresh:
        raw = open(a.yt_refresh, encoding="utf-8-sig").read().strip()
        for line in raw.splitlines():
            if line.strip().startswith("YT_REFRESH_TOKEN="):
                raw = line.split("=", 1)[1].strip().strip('"'); break
        K["YT_REFRESH_TOKEN"] = raw.splitlines()[0].strip()
    if a.yt_category:
        K["YT_CATEGORY"] = a.yt_category
    at = datetime.fromisoformat(a.at.replace("Z", "+00:00")).astimezone(timezone.utc)
    mins = (at - datetime.now(timezone.utc)).total_seconds() / 60
    at_s = at.strftime("%Y-%m-%dT%H:%M:%SZ")
    plats = [p.strip() for p in a.platforms.split(",") if p.strip()]
    done = d.get("pub_ids") or {}
    plats = [p for p in plats if not (done.get(p) or done.get("buffer_" + p))]       # rejouable : on saute ce qui est déjà fait
    res = {"id": d.get("_id") or d.get("titre"), "at": at_s, "links": {}, "ids": {}, "errors": {}, "notes": []}
    miss = [k for k in ("video", "video_v") if not d.get(k)] + ([] if d.get("video_x") or "x" not in plats else ["video_x"])
    if miss:
        raise SystemExit("champs manquants dans le document : " + ", ".join(miss))
    if mins < 20:
        raise SystemExit(f"heure de sortie trop proche ou passée ({at_s}, dans {mins:.0f} min) : YouTube et Facebook exigent au moins ~15 min")
    if mins > 60 * 24 * 29:
        raise SystemExit("heure de sortie à plus de 29 jours : Facebook refuse")
    if a.dry_run:
        res["notes"].append("dry-run : " + ", ".join(plats) + " · clés : " + ", ".join(sorted(k for k in K if K[k])))
    else:
        for p, fn in (("youtube", youtube), ("facebook", facebook)):
            if p in plats:
                try:
                    fn(d, K, at_s, res)
                except Exception as e:
                    res["errors"][p] = short(e)
        rest = [p for p in plats if p in ("instagram", "tiktok", "x")]
        if rest:
            if not res["links"].get("youtube") and done.get("youtube"):
                res["links"]["youtube"] = "https://youtu.be/" + done["youtube"]
            try:
                buffer_sched(d, K, at_s, rest, res)
            except Exception as e:
                for p in rest:
                    res["errors"].setdefault(p, short(e))
    json.dump(res, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("at", "links", "errors", "notes")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
