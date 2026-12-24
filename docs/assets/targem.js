/* targem.js: Aramaic (and the Talmud's Hebrew) into English, phrase by phrase.
   Every phrase is scored both ways, P(english | aramaic) and P(aramaic | english), and the
   English is held together by a two-word language model. The table comes from tools/targem.py. */
(function (g) {
"use strict";
const FIN = { "ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ" };
const skel = w => { w = w.replace(/["״'׳]/g, "").replace(/[ךםןףץ]/g, c => FIN[c]); if (w.length < 3) return w; return (w[0] + w.slice(1, -1).replace(/[יו]/g, "") + w.at(-1)).replace(/ה$/, "א"); };
const words = s => s.replace(/<[^>]*>/g, " ").replace(/\u05be/g, " ").replace(/[\u0591-\u05c7]/g, "").replace(/\([^)]*\)|\[[^\]]*\]/g, " ").match(/[א-ת]+(?:["״'׳][א-ת]*)?/g) || [];
/* the little words written onto the front of the next one */
const PRE = { "ו": "and", "ד": "that", "ש": "that", "ב": "in", "ל": "to", "כ": "like", "מ": "from", "ה": "the", "א": "on" };
const W = { fwd: 1, back: 1, lm: .4, phrase: -1, word: 1.1, unk: -9 };
function look(T, f) { if (T.phrases[f]) return { o: T.phrases[f], how: "table" };
  if (!f.includes(" ")) for (const n of [1, 2]) if (f.length > n + 1) { const p = [...f.slice(0, n)], r = f.slice(n); if (p.every(c => PRE[c]) && T.phrases[r]) return { o: T.phrases[r].map(([e, a, b]) => [p.map(c => PRE[c]).join(" ") + " " + e, a - 1, b - 1]), how: "prefix" }; }
  return null; }
function lm(T, a, b) { const x = T.bi[a]; return x && x[b] !== undefined ? x[b] : (T.uni[b] ?? -14) - .9; }
function translate(T, text, w = W) { const raw = words(text), s = raw.map(skel), n = s.length, beam = Array.from({ length: n + 1 }, () => new Map()); beam[0].set("<s>", { v: 0, last: "<s>", back: null });
  for (let i = 0; i < n; i++) { const H = [...beam[i].values()].sort((a, b) => b.v - a.v).slice(0, 14); if (!H.length) continue;
    for (let k = 1; k <= 4 && i + k <= n; k++) { const L = look(T, s.slice(i, i + k).join(" ")); if (!L && k > 1) continue; const O = L ? L.o : [["‹" + raw[i] + "›", 0, 0]];
      for (const [e, p, q] of O) { const t = e.split(" "); for (const h of H) { let v = h.v + w.fwd * p + w.back * q + w.phrase + w.word * t.length + (L ? 0 : w.unk), last = h.last; if (L) for (const x of t) { v += w.lm * lm(T, last, x); last = x; }
        const m = beam[i + k], o = m.get(last); if (!o || o.v < v) m.set(last, { v, last, back: h, i, k, e, how: L ? L.how : "unknown" }); } } } }
  let b = [...beam[n].values()].reduce((a, h) => { const v = h.v + w.lm * lm(T, h.last, "</s>"); return !a || v > a.f ? { h, f: v } : a; }, null), out = []; for (let h = b && b.h; h && h.back; h = h.back) out.unshift({ words: raw.slice(h.i, h.i + h.k), key: s.slice(h.i, h.i + h.k).join(" "), english: h.e, how: h.how });
  return out; }
const tidy = P => { let t = P.map(p => p.english).join(" ").replace(/ ([.,;:?!])/g, "$1").replace(/([.,;:?!])(?:[.,;:?!])+/g, "$1").replace(/^[.,;:?! ]+/, ""); return t.replace(/(^|[.?!] )([a-z])/g, (m, a, b) => a + b.toUpperCase()).replace(/\bi\b/g, "I"); };
const senses = (T, key) => { const L = look(T, key); return L ? { how: L.how, list: L.o.map(([e, p]) => ({ english: e, share: Math.exp(p) })) } : null; };
const API = { skel, words, translate, tidy, senses, W };
if (typeof module !== "undefined" && module.exports) module.exports = API; else g.TARGEM = API;
})(typeof globalThis !== "undefined" ? globalThis : this);
