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
/* The other languages. A table names its own in T.lang; without one it is the Talmud's. */
const sign = w => w.normalize("NFC").toLowerCase().replace(/[₀-₉]/g, c => "0123456789"["₀₁₂₃₄₅₆₇₈₉".indexOf(c)]).replace(/sz/g, "š").replace(/s,/g, "ṣ").replace(/t,/g, "ṭ").replace(/[ŋĝ]/g, "g").replace(/ḫ/g, "h").replace(/[ʾ’'ˀ]/g, "").replace(/[{}]/g, "-").replace(/@[a-z0-9]+/g, "").replace(/[[\]<>⸢⸣⌈⌉#?!*]/g, "").replace(/-+/g, "-").replace(/^-|-$/g, "");
const cunei = { words: s => s.replace(/\.\.\.|…/g, " … ").split(/\s+/).filter(w => sign(w) && !/^[.,;:\/]+$/.test(w)), skel: sign, pre: {}, stem: true };
/* Oxford writes some signs otherwise than CDLI. The equivalents are CDLI's own (ETCSL2conll). */
const SAME = {"ud": "u4", "šag4": "ša3", "dug4": "du11", "kug": "ku3", "giš": "geš", "digir": "dingir", "dug3": "du10", "sag9": "sa6", "bal": "bala", "pad3": "pa3", "zag": "za3", "til3": "ti", "zig3": "zi", "sipad": "sipa", "gud": "gu4", "tud": "tu", "gi6": "ge6", "kalag": "kal", "id2": "i7", "kur9": "ku4", "barag": "bara2", "ed3": "e11", "geštug2": "geštu2", "sig9": "si", "gig2": "ge6", "dub3": "du10", "tur5": "tu", "taka4": "tak4", "eger": "egir", "itid": "iti", "giš3": "geš3", "teg3": "te", "gig4": "gin2", "nisig": "nisi", "arad2": "ARAD2"};
const sumer = { ...cunei, skel: w => sign(w).split("-").map(c => SAME[c] || c).join("-") };
const syr = { words: s => s.normalize("NFD").match(/[\u0710-\u074f][\u0300-\u036f\u0710-\u074f]*/g) || [], skel: w => w.normalize("NFD").replace(/[^\u0710-\u072f]|\u0711/g, ""), pre: { "ܘ": "and", "ܕ": "that", "ܒ": "in", "ܠ": "to" },
  /* ܐܝܬܘܗܝ ܗܘܐ is one verb, "was": it is never divided, and no word of Syriac is read as a bare comma */
  unit: (a, b) => /^ܐܝܬ/.test(a) && /^ܗܘ[ܐܬܘܝ]$/.test(b), said: true };
const TONGUE = { arc: { words, skel, pre: PRE }, sux: sumer, akk: cunei, syc: syr }, tongue = T => TONGUE[T.lang] || TONGUE.arc;
const W = { fwd: 1, back: 1, lm: .4, phrase: -1, word: 1.1, unk: -9 };
function look(T, f) { const L = tongue(T), PRE = L.pre; if (T.phrases[f]) { const o = L.said ? T.phrases[f].filter(x => /[a-z0-9]/.test(x[0])) : T.phrases[f]; if (o.length) return { o, how: "table" }; if (f.includes(" ")) return null; }
  if (!f.includes(" ")) for (const n of [1, 2]) if (f.length > n + 1) { const p = [...f.slice(0, n)], r = f.slice(n); if (p.every(c => PRE[c]) && T.phrases[r]) return { o: T.phrases[r].map(([e, a, b, r]) => [p.map(c => PRE[c]).join(" ") + " " + e, a - 1, b - 1, r]), how: "prefix" }; }
  /* a word with an unknown ending is read by the part of it that is known */
  if (L.stem && f.includes("-") && !f.includes(" ")) { const g = f.split("-"); for (let k = g.length - 1; k >= Math.max(1, g.length / 2); k--) { const r = g.slice(0, k).join("-"); if (r.length > 1 && T.phrases[r]) return { o: T.phrases[r].slice(0, 3).map(([e, a, b, r]) => [e, a - 1.5, b - 1, r]), how: "stem" }; } }
  return null; }
function lm(T, a, b) { const x = T.bi[a]; return x && x[b] !== undefined ? x[b] : (T.uni[b] ?? -14) - .9; }
const said = e => e.replace(/[^a-z0-9 ]/g, "").replace(/ +/g, " ").trim();
function translate(T, text, w = { ...W, ...T.weights }, ban) { const L0 = tongue(T), raw = L0.words(text), s = raw.map(L0.skel), n = s.length, beam = Array.from({ length: n + 1 }, () => new Map()); beam[0].set("<s>", { v: 0, last: "<s>", back: null });
  const cut = i => i > 0 && i < n && !!L0.unit && L0.unit(s[i - 1], s[i]);
  for (let i = 0; i < n; i++) { const H = [...beam[i].values()].sort((a, b) => b.v - a.v).slice(0, 14); if (!H.length) continue;
    for (let k = 1; k <= 4 && i + k <= n; k++) { if (cut(i + k)) continue; const L = look(T, s.slice(i, i + k).join(" ")) || (k === 2 && cut(i + 1) ? look(T, s[i + 1]) : null); if (!L && k > 1) continue; const O = L ? L.o : [["‹" + raw[i] + "›", 0, 0]];
      for (const [e, p, q, r = 0] of O) { if (ban && ban.i === i && ban.k === k && ban.e === said(e)) continue; const t = e.split(" "); for (const h of H) { let v = h.v + r + w.fwd * p + w.back * q + w.phrase + w.word * t.length + (L ? 0 : w.unk), last = h.last; if (L) for (const x of t) { v += w.lm * lm(T, last, x); last = x; }
        const m = beam[i + k], o = m.get(last); if (!o || o.v < v) m.set(last, { v, last, back: h, i, k, e, how: L ? L.how : "unknown" }); } } } }
  let b = [...beam[n].values()].reduce((a, h) => { const v = h.v + w.lm * lm(T, h.last, "</s>"); return !a || v > a.f ? { h, f: v } : a; }, null), out = []; out.score = b ? b.f : -Infinity; for (let h = b && b.h; h && h.back; h = h.back) out.unshift({ words: raw.slice(h.i, h.i + h.k), key: s.slice(h.i, h.i + h.k).join(" "), english: h.e, how: h.how, i: h.i });
  return out; }
/* The runner-up: the best whole reading that says something else. Each phrase of the draft is
   refused in turn and the passage read again; the nearest of those readings is kept. */
function rival(T, text, P = translate(T, text)) { const all = said(P.map(p => p.english).join(" ")); let best = null;
  for (const p of P) { if (p.how === "unknown") continue; const Q = translate(T, text, undefined, { i: p.i, k: p.words.length, e: said(p.english) }); if (Q.length && said(Q.map(q => q.english).join(" ")) !== all && (!best || Q.score > best.score)) best = Q; }
  return best; }
const tidy = P => { let t = P.map(p => p.english).join(" ").replace(/ ([.,;:?!])/g, "$1").replace(/([.,;:?!])(?:[.,;:?!])+/g, "$1").replace(/^[.,;:?! ]+/, ""); return t.replace(/(^|[.?!] )([a-z])/g, (m, a, b) => a + b.toUpperCase()).replace(/\bi\b/g, "I"); };
const senses = (T, key) => { const L = look(T, key); return L ? { how: L.how, list: L.o.map(([e, p]) => ({ english: e, share: Math.exp(p) })) } : null; };
const API = { skel, words, tongue, translate, rival, tidy, senses, W };
if (typeof module !== "undefined" && module.exports) module.exports = API; else g.TARGEM = API;
})(typeof globalThis !== "undefined" ? globalThis : this);
