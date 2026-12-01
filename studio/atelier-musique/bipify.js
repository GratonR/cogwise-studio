/* Bip-mélodification : un fichier audio -> une partition BeepMelody (même format que « Claude compose »).
   Tout se calcule dans le navigateur, rien n'est envoyé :
   1. décodage + mono 22 050 Hz ; 2. enveloppe d'attaques (flux spectral) -> tempo (autocorrélation 70-170 BPM) et phase des temps ;
   3. chroma global -> tonalité (profils de Krumhansl, majeur/mineur) ; 4. chroma par mesure -> accord diatonique -> grille de 4 mesures la plus fréquente ;
   5. par bloc de 4 mesures : énergie -> batterie/basse/claviers ; hauteur dominante par croche (spectre à produit harmonique, 180-1100 Hz)
      -> degré de la gamme -> mélodie. Résultat : une partition éditable (on peut ensuite la retoucher avec Claude). */
const BIP = (() => {
  const SR = 22050, N = 2048, HOP = 512;
  function fft(re, im){ const n = re.length;
    for (let i = 1, j = 0; i < n; i++){ let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j){ [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
    for (let len = 2; len <= n; len <<= 1){ const a = -2 * Math.PI / len, wr = Math.cos(a), wi = Math.sin(a);
      for (let i = 0; i < n; i += len){ let cr = 1, ci = 0;
        for (let k = 0; k < len / 2; k++){ const ur = re[i + k], ui = im[i + k], xr = re[i + k + len / 2], xi = im[i + k + len / 2];
          const vr = xr * cr - xi * ci, vi = xr * ci + xi * cr; re[i + k] = ur + vr; im[i + k] = ui + vi; re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi;
          const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t; } } } }
  const HANN = n => { const w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = .5 - .5 * Math.cos(2 * Math.PI * i / (n - 1)); return w; };
  function spec(x, at, n, win){ const re = new Float32Array(n), im = new Float32Array(n);
    for (let i = 0; i < n; i++){ const k = at + i; re[i] = (k >= 0 && k < x.length ? x[k] : 0) * win[i]; } fft(re, im);
    const m = new Float32Array(n / 2); for (let i = 0; i < n / 2; i++) m[i] = Math.hypot(re[i], im[i]); return m; }
  async function decode(file){
    const buf = await file.arrayBuffer(); const tmp = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 2, 44100);
    const ab = await tmp.decodeAudioData(buf.slice(0));
    const len = Math.min(ab.duration, 240) * SR | 0, oc = new OfflineAudioContext(1, len, SR), s = oc.createBufferSource(); s.buffer = ab; s.connect(oc.destination); s.start();
    const r = await oc.startRendering(); return r.getChannelData(0); }
  const KMAJ = [6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88], KMIN = [6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17];
  const NAMES = ["C","C#","D","Eb","E","F","F#","G","Ab","A","Bb","B"];
  const corr = (a, b) => { const ma = a.reduce((s, v) => s + v, 0) / 12, mb = b.reduce((s, v) => s + v, 0) / 12; let n = 0, da = 0, db = 0;
    for (let i = 0; i < 12; i++){ n += (a[i] - ma) * (b[i] - mb); da += (a[i] - ma) ** 2; db += (b[i] - mb) ** 2; } return n / Math.sqrt(da * db || 1); };
  async function analyse(file, onStep){
    const say = s => onStep && onStep(s);
    say("Décodage…"); const x = await decode(file); const W = HANN(N), nf = Math.floor((x.length - N) / HOP);
    if (nf < 100) throw new Error("son trop court (au moins 10 s)");
    say("Tempo…"); const env = new Float32Array(nf), rms = new Float32Array(nf), low = new Float32Array(nf), chroma = Array.from({ length: nf }, () => null);
    let prev = null; const binHz = SR / N;
    for (let f = 0; f < nf; f++){ const m = spec(x, f * HOP, N, W); let fl = 0, e = 0, lo = 0; const cur = new Float32Array(N / 2);
      for (let i = 1; i < N / 2; i++){ const v = Math.log1p(m[i] * 10); cur[i] = v; if (prev){ const d = v - prev[i]; if (d > 0) fl += d; } e += m[i] * m[i]; if (i * binHz < 150) lo += m[i]; }
      prev = cur;
      env[f] = fl; rms[f] = Math.sqrt(e); low[f] = lo;
      const c = new Float32Array(12); for (let i = 2; i < N / 2 - 1; i++){ const hz = i * binHz; if (hz < 100 || hz > 800 || m[i] <= m[i - 1] || m[i] <= m[i + 1]) continue; const pc = ((Math.round(12 * Math.log2(hz / 440)) + 69) % 12 + 12) % 12; c[pc] += m[i]; }
      chroma[f] = c; if (f % 400 === 0) await new Promise(r => setTimeout(r)); }
    const mean = env.reduce((s, v) => s + v, 0) / nf; for (let f = 0; f < nf; f++) env[f] = Math.max(0, env[f] - mean);
    const fps = SR / HOP; let best = 0, bpm = 120;
    for (let b = 70; b <= 170; b += .5){ const lag = fps * 60 / b; let s = 0, n = 0;
      for (let f = 0; f + lag * 2 < nf; f++){ const l1 = env[Math.round(f + lag)], l2 = env[Math.round(f + 2 * lag)]; s += env[f] * (l1 + .5 * l2); n++; }
      s = s / n * Math.exp(-((Math.log2(b / 120)) ** 2) / (2 * .6 ** 2)); if (s > best){ best = s; bpm = b; } }
    bpm = Math.round(bpm); const bf = fps * 60 / bpm; let ph = 0, bp = -1;
    for (let o = 0; o < bf; o += .5){ let s = 0; for (let t = o; t < nf; t += bf) s += env[Math.round(t)] + .7 * low[Math.round(t)] / (1 + low[Math.round(t)]); if (s > bp){ bp = s; ph = o; } }
    say("Tonalité…"); const tot = new Float32Array(12); chroma.forEach(c => c.forEach((v, i) => tot[i] += v));
    let key = { r: 0, sc: "minor", s: -9 }; for (let r = 0; r < 12; r++) for (const [sc, P] of [["major", KMAJ], ["minor", KMIN]]){ const rot = P.map((_, i) => P[(i - r + 12) % 12]); const s = corr(tot, rot); if (s > key.s) key = { r, sc, s }; }
    const SC = key.sc === "major" ? [0,2,4,5,7,9,11] : [0,2,3,5,7,8,10];
    say("Accords…"); const nb = Math.floor((nf - ph) / (bf * 4)); if (nb < 4) throw new Error("morceau trop court pour en tirer des mesures");
    const bars = []; for (let b = 0; b < nb; b++){ const c = new Float32Array(12); const f0 = Math.round(ph + b * 4 * bf), f1 = Math.round(ph + (b + 1) * 4 * bf);
      for (let f = f0; f < f1 && f < nf; f++) chroma[f].forEach((v, i) => c[i] += v);
      let bd = 0, bs = -1e9; for (let d = 0; d < 7; d++){ const tones = [0, 2, 4].map(k => (key.r + SC[(d + k) % 7]) % 12); const s = tones.reduce((a, t, k) => a + c[t] * (k === 0 ? 1.3 : 1), 0); if (s > bs){ bs = s; bd = d; } }
      let e = 0, lo = 0, on = 0; for (let f = f0; f < f1 && f < nf; f++){ e += rms[f]; lo += low[f]; on += env[f]; } const n = Math.max(1, f1 - f0);
      bars.push({ d: bd, e: e / n, lo: lo / n, on: on / n, f0, f1 }); }
    const cnt = {}; for (let b = 0; b + 4 <= nb; b += 4){ const k = bars.slice(b, b + 4).map(x => x.d).join(","); cnt[k] = (cnt[k] || 0) + 1; }
    const progression = (Object.entries(cnt).sort((a, b) => b[1] - a[1])[0] || ["0,5,3,4"])[0].split(",").map(Number);
    say("Mélodie…"); const W2 = HANN(4096), R = 48 + key.r + (key.r > 6 ? -12 : 0), lead0 = R + 24;
    const q = a => { const s = [...a].sort((u, v) => u - v); return p => s[Math.min(s.length - 1, Math.floor(p * s.length))] || 0; };
    const qe = q(bars.map(b => b.e)), qo = q(bars.map(b => b.on)), ql = q(bars.map(b => b.lo));
    const sections = []; const nsec = Math.min(12, Math.floor(nb / 4));
    for (let s = 0; s < nsec; s++){ const B4 = bars.slice(s * 4, s * 4 + 4), e = B4.reduce((a, b) => a + b.e, 0) / 4, on = B4.reduce((a, b) => a + b.on, 0) / 4, lo = B4.reduce((a, b) => a + b.lo, 0) / 4;
      const drums = on > qo(.75) ? 3 : on > qo(.5) ? 2 : on > qo(.25) ? 1 : 0, bass = lo > ql(.6) ? 2 : lo > ql(.3) ? 1 : 0, keys = e > qe(.5) ? 2 : 1;
      const mel = []; const f0 = B4[0].f0; let conf = [];
      for (let st = 0; st < 32; st++){ const fr = Math.round(f0 + st * bf / 2), at = fr * HOP; const m = spec(x, at, 4096, W2); const hz = SR / 4096;
        let bb = 0, bv = 0; for (let i = Math.floor(300 / hz); i < 1400 / hz; i++){ if (m[i] <= m[i - 1] || m[i] <= m[i + 1]) continue; const v = m[i] + .5 * (m[2 * i] || 0); if (v > bv){ bv = v; bb = i; } }
        let mm = 0; for (let i = Math.floor(300 / hz); i < 1400 / hz; i++) mm += m[i]; mm /= (1400 - 300) / hz;
        const midi = 69 + 12 * Math.log2(bb * hz / 440); conf.push({ st, midi, c: m[bb] / (mm || 1) }); }
      const th = q(conf.map(c => c.c))(.45);
      for (const c of conf){ if (c.c < th || !Number.isFinite(c.midi)) continue;
        let bd = 0, bdist = 99; for (let d = -7; d <= 16; d++){ const k = SC.length, o = Math.floor(d / k), p = lead0 + 12 * o + SC[((d % k) + k) % k]; const dist = Math.abs(p - c.midi); if (dist < bdist){ bdist = dist; bd = d; } }
        const last = mel[mel.length - 1]; if (last && last[1] === bd && Math.abs(last[0] + last[2] - c.st / 2) < .01) last[2] += .5; else mel.push([c.st / 2, bd, .5]); }
      const lead = drums >= 3 ? "lead" : drums === 0 ? "bell" : "mallet";
      sections.push({ name: s === 0 ? "intro" : s === nsec - 1 ? "fin" : drums >= 3 ? "drop" : drums <= 1 ? "couplet" : "montée", bars: 4, keys, pad: drums >= 2 ? 1 : 0, bass, drums, arp: drums >= 3 ? 1 : 0, lead, melody: mel.slice(0, 64) }); }
    const all = sections.flatMap(x => x.melody.map(m => m[1])).sort((a, b) => a - b), med = all.length ? all[all.length >> 1] : 4;
    const sh = med < 0 ? 7 * Math.ceil(-med / 7) : med > 9 ? -7 : 0;   /* la mélodie au registre de la voix lead (une octave près) */
    if (sh) sections.forEach(x => x.melody.forEach(m => { m[1] = Math.max(-7, Math.min(16, m[1] + sh)); }));
    const title = ("Bip · " + String(file.name || "son").replace(/\.[^.]+$/, "")).slice(0, 60);
    return { title, bpm, root: NAMES[key.r], scale: key.sc, progression, sections };
  }
  return { analyse };
})();
