#!/usr/bin/env node
/* tokyo-subway-day : copy of tools/render_score.js (same Atelier synth, embed.html) + --notes notes.json :
   extra melody notes [{b (beats from 0), d (degree), l (beats), k (lead timbre), sec, i}] added to the score's events,
   because an Atelier score section loops a 4-bar melody (max 64 notes) and this episode needs 1 note = 1 train at the
   real frequency of the trains (bands of 1 to 4 bars). Usage: node tokyo_subway_day_render.js --score s.json --notes n.json --wav w --events e */
/* Render an Atelier score to WAV with the exact Atelier synth (offline, faster than real time), optionally
   re-voicing the melody with a data series ("partir de la musique", BeepMelody).

   node tools/render_score.js --score score.json --wav music.wav --events events.json [--data data.json] [--sr 44100]

   score.json : an Atelier score {title,bpm,root,scale,progression,sections[...]} (or an Atelier library doc: versions[cur].score).
   data.json  : {values:[...], labels?:[...], lo?:deg, hi?:deg, invert?:false, sections?:[[i0,i1], ...]}
                Every melody note of the score (marimba / bell / lead...) gets one data point, in time order; the
                note's rhythm stays, its pitch becomes the value (low value = low degree, high = high).
                With sections, the data slice [i0,i1) goes to the notes of section k (resampled inside it if the
                counts differ); otherwise the whole series is spread over all melody notes.
                The report says, per section, how many notes there are: pick the data resolution to match
                (1 note = 1 event) or stretch/shorten sections in the score.
   events.json: the event list {title,bpm,total,secs,events} (same format as dump_events.py: the Atelier plays it,
                and the video module reads the note times + data index `i` to sync the picture).
*/
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const arg = k => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : null; };
const notesPath = arg("notes"), scorePath = arg("score"), wav = arg("wav"), evOut = arg("events"), dataPath = arg("data"), SR = +(arg("sr") || 44100);
if (!scorePath || !wav) { console.error("usage: --score score.json --wav out.wav [--events ev.json] [--data data.json]"); process.exit(2); }
let score = JSON.parse(fs.readFileSync(scorePath, "utf8"));
if (score.versions) score = score.versions[score.cur || 0].score;
const EXTRA = notesPath ? JSON.parse(fs.readFileSync(notesPath, "utf8")) : [];
const data = dataPath ? JSON.parse(fs.readFileSync(dataPath, "utf8")) : null;
const embed = path.resolve(__dirname, "../../atelier-musique/embed.html");

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  p.on("pageerror", e => console.error("page:", e.message));
  await p.addInitScript(o => { window.__AM_ONLY = o; window.__AM_OFFLINE = true; try { localStorage.setItem("am-tour", "1"); } catch (_) {} }, process.env.AM_ONLY || "");
  await p.goto("file://" + embed);
  await p.waitForFunction(() => window.__AM, null, { timeout: 15000 });
  const res = await p.evaluate(async ({ score, data, SR, EXTRA }) => {
    const A = window.__AM, S = A.clean(score), song = A.fromScore(S), E = song.E;
    { const sc = A.SCALES[S.scale], R = 48 + A.NOTE[S.root] + (A.NOTE[S.root] > 6 ? -12 : 0), B = 60 / S.bpm;
      for (const x of EXTRA) E.push({ t: x.b * B, k: x.k, m: R + 24 + A.deg(x.d, sc), d: x.l * B, v: x.v ?? .4, sec: x.sec, i: x.i });
      E.sort((a, b) => a.t - b.t); }
    const lead = E.filter(e => A.LEADK.includes(e.k));
    const report = song.secs.map((s, k) => ({ name: s.name, t0: +s.t0.toFixed(2), t1: +s.t1.toFixed(2), notes: lead.filter(e => e.sec === k).length }));
    if (data && data.values && data.values.length){
      const sc = A.SCALES[S.scale], R = 48 + A.NOTE[S.root] + (A.NOTE[S.root] > 6 ? -12 : 0);
      const degs = S.sections.flatMap(x => x.melody.map(m => m[1]));
      const lo = data.lo ?? Math.min(...degs), hi = data.hi ?? Math.max(...degs);
      const V = data.values.map(Number), vmin = Math.min(...V), vmax = Math.max(...V);
      const pick = (arr, n, j) => arr[Math.min(arr.length - 1, Math.round(n > 1 ? j * (arr.length - 1) / (n - 1) : 0))];
      const assign = (notes, idx) => notes.forEach((e, j) => { const i = pick(idx, notes.length, j), v = V[i];
        let x = vmax > vmin ? (v - vmin) / (vmax - vmin) : .5; if (data.invert) x = 1 - x;
        const d = Math.round(lo + x * (hi - lo)); e.m = R + 24 + A.deg(d, sc); e.i = i; e.val = v; });
      const all = [...V.keys()];
      if (data.sections) data.sections.forEach(([i0, i1], k) => assign(lead.filter(e => e.sec === k), all.slice(i0, i1)));
      else assign(lead, all);
      report.forEach((r, k) => { r.data = data.sections ? (data.sections[k] ? data.sections[k][1] - data.sections[k][0] : 0) : null; });
    }
    const dur = song.total + 1.5;
    window.AudioContext = function(){ return new OfflineAudioContext(2, Math.ceil(SR * dur), SR); };
    A.audio(); const ctx = A.ctx();
    const ONLY = (window.__AM_ONLY || "").split(",").filter(Boolean);
    for (const e of E) if (!ONLY.length || ONLY.includes(e.k)) A.play(e, e.t + .05);
    const buf = await ctx.startRendering();
    const L = buf.getChannelData(0), Rr = buf.getChannelData(1), n = L.length;
    let peak = 0; for (let i = 0; i < n; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(Rr[i]));
    const g = peak > 0 ? .89 / peak : 1, out = new Int16Array(n * 2);
    for (let i = 0; i < n; i++){ out[2 * i] = Math.max(-1, Math.min(1, L[i] * g)) * 32767; out[2 * i + 1] = Math.max(-1, Math.min(1, Rr[i] * g)) * 32767; }
    const u8 = new Uint8Array(out.buffer); let s = ""; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    const ev = E.map(({ sec, ...e }) => Object.assign(e, { t: +(e.t + .05).toFixed(3) }));
    return { pcm: btoa(s), n, report, total: +dur.toFixed(2), secs: song.secs.map(x => ({ name: x.name, t0: +(x.t0 + .05).toFixed(2), t1: +(x.t1 + .05).toFixed(2) })), events: ev, bpm: S.bpm, title: S.title, notes: lead.length };
  }, { score, data, SR, EXTRA });
  const pcm = Buffer.from(res.pcm, "base64"), hdr = Buffer.alloc(44);
  hdr.write("RIFF", 0); hdr.writeUInt32LE(36 + pcm.length, 4); hdr.write("WAVEfmt ", 8); hdr.writeUInt32LE(16, 16); hdr.writeUInt16LE(1, 20); hdr.writeUInt16LE(2, 22);
  hdr.writeUInt32LE(SR, 24); hdr.writeUInt32LE(SR * 4, 28); hdr.writeUInt16LE(4, 32); hdr.writeUInt16LE(16, 34); hdr.write("data", 36); hdr.writeUInt32LE(pcm.length, 40);
  fs.writeFileSync(wav, Buffer.concat([hdr, pcm]));
  if (evOut) fs.writeFileSync(evOut, JSON.stringify({ title: res.title, bpm: res.bpm, total: res.total, secs: res.secs, events: res.events }));
  console.log(JSON.stringify({ wav, seconds: +(res.n / SR).toFixed(2), melody_notes: res.notes, sections: res.report }, null, 1));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
