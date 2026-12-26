#!/usr/bin/env python3
"""scribe_hand.py - let the scribe of Vat. lat. 8565 write the lost word again, and measure it.

Page 375, column b, line 17: pontifex [rubbed] episcopalem. Windberg has publicitus there,
Linz pollicitus.

1. Hand.   38 words of column b are measured on the photograph. The width of a word is modelled
           as the sum of its letters in five classes, and tested by hiding each word in turn.
           The model then gives the width of each candidate, to set beside the space.
2. Traces. Each candidate is assembled from the scribe's own letters on the same page. Its ink is
           laid over the space at every position and correlated with the red-brown colour left
           there. Every other measured word of a similar length is tried in the same way.
           All words are first brought to the same sharpness.
3. Trials. Step 2 is repeated over a grid of settings, and the ranks are counted.
4. Orders. The same letters are tried in every other order, to see whether the word matters or
           only the pieces.

The Library's photographs are fetched, used and not stored.

    python3 tools/scribe_hand.py               # fetches ten crops; writes docs/data/scribe-hand.json
    python3 tools/scribe_hand.py --cache DIR   # reads the crops from DIR/<name>.png instead
"""
import io, itertools, json, sys, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur
OUT = Path(__file__).resolve().parent.parent / "docs/data/scribe-hand.json"
IIIF = "https://digi.vatlib.it/iiifimage/MSS_Vat.lat.8565/Vat.lat.8565_0382_pa_0375.jp2/"
# crop: region of the scan (x, y, w, h), width asked for
CROPS = {"gap": (1570,1755,420,130,1400), "pub": (1210,2590,130,110,1040), "lic": (570,2670,130,110,1040),
         "qui": (1420,595,260,120,1400), "pri": (1770,1840,260,120,1400), "pot": (940,2660,260,120,1400),
         "b1": (1380,430,860,640,1330), "b2": (1380,1060,860,640,1330), "b3": (1380,1840,860,640,1330)}
# the scribe's letters: crop, left, right, baseline, in scan pixels
LETTERS = {"pub": ("pub",1225.5,1298.5,2659), "l": ("lic",581,595.5,2724), "lic": ("lic",581,621.5,2724),
           "itu": ("qui",1480,1537,672), "s": ("pri",1905,1926,1922.5), "po": ("pot",957,995,2732.6)}
WORDS = {"publicitus": ["pub",0,"lic",0,"itu","s"], "pollicitus": ["po",0,"l",0,"lic",0,"itu","s"]}
SPACE = (1746, 1957, 1840)                      # left edge, right edge, baseline of the rubbed space
# words of column b: crop, word, left, right, baseline, in 1/1.4404 scan pixels from 32.6 px left of the crop
K, X0, Y0 = 1.4404, 32.6, 1.0
HAND = [("b1",*t) for t in [("miracula",105,340,100),("rabilem",98,335,225),("bonefacium",770,1092,235),("quanta",102,308,460),("fecerit",424,614,462),("meritis",710,912,470),("beati",930,1094,480),("martyris",106,374,572),("kiliani",386,592,570),("narratione",268,602,690),("idem",222,374,800)]] + \
       [("b2",*t) for t in [("bonefatio",98,350,140),("fateri",1004,1170,140),("tempore",670,912,262),("qualiter",102,334,510),("corpora",876,1112,515),("posita",108,262,630),("erant",268,430,630),("episcopali",442,722,632),("dignitate",730,1010,632),("subli",1026,1162,630),("quia",394,526,742),("huius",800,956,745),("operis",958,1126,742),("tendimus",98,372,860),("narrationis",724,1058,862)]] + \
       [("b3",*t) for t in [("sedem",114,270,100),("primus",624,812,105),("quomodo",108,360,225),("martyrum",368,656,225),("corpora",674,894,225),("indecenter",108,390,348),("posita",404,546,352),("fuerint",550,752,352),("ipsius",182,322,465),("poterimus",426,696,465),("bimus",108,266,575),("laudem",360,562,575)]]
CLASSES = {"i": "ij", "l": "l", "m": "m", "c e s t f r": "cestfr", "a b d g h n o p q u x y k": "abdghnopqukyx"}
U, UP, DN = 4, 48, 24                           # working pixels per scan pixel; above and below the baseline

def load(cache):
    im = {}
    for n, (x, y, w, h, wide) in CROPS.items():
        if cache: im[n] = Image.open(Path(cache)/f"{n}.png").convert("RGB"); continue
        r = urllib.request.Request(f"{IIIF}{x},{y},{w},{h}/{wide},/0/default.jpg", headers={"User-Agent": "Kiliani scribe_hand"})
        im[n] = Image.open(io.BytesIO(urllib.request.urlopen(r, timeout=60).read())).convert("RGB")
    return im
def red(im, s):
    a = np.asarray(im).astype(float); a = np.dstack([blur(a[..., i], s) for i in range(3)])
    return np.log(a[..., 0]+1) - np.log(a[..., 2]+1)
def cut(im, n, x0, x1, base):                   # scan coordinates -> one strip at U px per scan px
    x, y, w, h, wide = CROPS[n]; s = im[n].width/w
    return im[n].transform((round((x1-x0)*U), (UP+DN)*U), Image.EXTENT, ((x0-x)*s, (base-UP-y)*s, (x1-x)*s, (base+DN-y)*s), Image.BICUBIC)
def place(n, a, b, y): x, yy, *_ = CROPS[n]; return x+(a-X0)/K, x+(b-X0)/K, yy+(y-Y0)/K
def assemble(im, parts, gap=3):
    ims = [cut(im, *LETTERS[p]) if p else None for p in parts]
    c = Image.new("RGB", (sum(i.width if i else gap*U for i in ims), (UP+DN)*U), (215,202,182)); x = 0
    for i in ims:
        if i: c.paste(i, (x, 0)); x += i.width
        else: x += gap*U
    return c
def soft(im): w, h = im.size; k = K/U; return im.resize((round(w*k), round(h*k)), Image.BICUBIC).resize((w, h), Image.BICUBIC)

def main():
    im = load(sys.argv[sys.argv.index("--cache")+1] if "--cache" in sys.argv else None)
    # 1. the hand
    rows = []
    for n, w, a, b, y in HAND:
        x0, x1, base = place(n, a, b, y); s = im[n].width/CROPS[n][2]; X, Y = CROPS[n][:2]
        c = red(im[n], 1); c = c-np.median(c); q = c[int((base-18-Y)*s):int((base+6-Y)*s), int((x0-X)*s):int((x1-X)*s)]
        k = np.where((q > .10).sum(0) >= 3)[0]; rows.append((w, (k[-1]-k[0]+1)/s))
    count = lambda w: [sum(ch in v for ch in w) for v in CLASSES.values()]
    A = np.array([count(w) for w, _ in rows], float); y = np.array([v for _, v in rows])
    fit = np.linalg.lstsq(A, y, rcond=None)[0]
    miss = [y[i]-A[i]@np.linalg.lstsq(np.delete(A, i, 0), np.delete(y, i), rcond=None)[0] for i in range(len(y))]
    widths = {w: round(float(np.array(count(w))@fit), 1) for w in [*WORDS, "primus"]}
    # 2 and 3. the traces
    strips = {w: soft(assemble(im, p)) for w, p in WORDS.items()}
    for i, (n, w, a, b, yb) in enumerate(HAND):
        x0, x1, base = place(n, a, b, yb)
        if 125 < x1-x0 <= SPACE[1]-SPACE[0]: strips[f"{w} {i}"] = soft(cut(im, n, x0, x1, base))
    hole = cut(im, "gap", *SPACE); trials = []
    for s, big, thr, base in itertools.product((3,4,6), (30,40,60), (.04,.06,.09), (-1,0,1)):
        R = red(cut(im, "gap", SPACE[0], SPACE[1], SPACE[2]+base), s); R = R-blur(R, big); sc = {}
        for w, t in strips.items():
            c = red(t, 2.5); m = np.clip((c-np.median(c)-thr)/.15, 0, 1); m[52*U:, -24*U:] = 0; m = m-m.mean(); best = -1
            for x in range(0, R.shape[1]-m.shape[1]+1, 6):
                r = R[:, x:x+m.shape[1]]; r = r-r.mean(); best = max(best, float((r*m).sum()/np.sqrt((m*m).sum()*(r*r).sum())))
            sc[w] = best
        o = sorted(sc, key=lambda w: -sc[w]); trials.append((o, sc))
    # 4. the same pieces in every order: is it the letters, or the word?
    R = red(hole, 4); R = R-blur(R, 40); orders = {}
    for w, parts in WORDS.items():
        parts = [p for p in parts if p]; sc = []
        for o in sorted(set(itertools.permutations(parts))):
            c = red(soft(assemble(im, [q for p in o for q in (p, 0)][:-1], 2)), 2.5); m = np.clip((c-np.median(c)-.06)/.15, 0, 1); m[52*U:, -24*U:] = 0; m = m-m.mean(); best = -1
            for x in range(0, R.shape[1]-m.shape[1]+1, 6):
                r = R[:, x:x+m.shape[1]]; r = r-r.mean(); best = max(best, float((r*m).sum()/np.sqrt((m*m).sum()*(r*r).sum())))
            sc.append((round(best, 3), "".join(o)))
        sc.sort(reverse=True); orders[w] = {"orders": len(sc), "place_of_the_true_word": 1+[t for _, t in sc].index("".join(parts)), "best": sc[:4]}
    first = {w: sum(o[0] == w for o, _ in trials) for w in WORDS}; top2 = sum(set(o[:2]) == set(WORDS) for o, _ in trials)
    mean = {w: round(float(np.mean([s[w] for _, s in trials])), 3) for w in strips}
    d = {"note": "The hand of Vat. lat. 8565, p. 375, column b, and the rubbed word in line 17. Generated by tools/scribe_hand.py. Widths in pixels of the Library's scan.",
         "space": SPACE[1]-SPACE[0], "words_measured": len(rows), "letter_widths": dict(zip(CLASSES, [round(float(v), 1) for v in fit])),
         "hidden_in_turn": {"typical_miss": round(float(np.std(miss)), 1), "mean_miss": round(float(np.mean(np.abs(miss))), 1)},
         "predicted_width": widths, "traces": {"words_tried": len(strips), "settings_tried": len(trials), "publicitus_first": first["publicitus"], "pollicitus_first": first["pollicitus"],
         "the_two_candidates_first_and_second": top2, "publicitus_above_pollicitus": sum(s["publicitus"] > s["pollicitus"] for _, s in trials), "same_letters_in_every_order": orders, "mean_score": dict(sorted(mean.items(), key=lambda t: -t[1])[:8])},
         "measured": [{"word": w, "width": round(float(v), 1)} for w, v in rows]}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1)+"\n", encoding="utf-8"); print(json.dumps({k: v for k, v in d.items() if k != "measured"}, ensure_ascii=False, indent=1))
main()
