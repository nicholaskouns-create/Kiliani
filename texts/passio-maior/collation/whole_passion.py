"""The whole Passio maior: where Vat. lat. 8565 and Brussels, KBR 9290 go together.

Vat. lat. 8565, pp. 366-375; Brussels, KBR 9290, f. 136v-138v; Windberg (Clm 22242),
f. 25r-29r; and Linz (Hs. 378), f. 146v-152r were read side by side on the libraries'
photographs on 22 December 2026, against Emmerich 1896, pp. 11-25 and his notes.
This is a list of places, not a full transcription. Each Vatican and Brussels reading
below was looked at twice.

Row: chapter, as Emmerich prints it, Vatican, page and column, Brussels, folio and column,
the witness Emmerich reports with the same reading ("" = he reports none), kind.
kind: "same" = both read alike; "gap" = both have lost the same words, and Brussels, or a
later hand in the Vatican copy, has patched the place.
Windberg and Linz have Emmerich's wording at every place listed (Linz: in regnis paternis).
"""
SHARED = [
 (1, "sanctorum martyrum certamina", "sanctorum certamina", "366b", "sanctorum certamina", "136va", "Ad", "same"),
 (1, "quamvis culpis retardantibus iter", "quamvis retardantibus iter", "366b", "quamvis ipse retardans iter", "136va", "", "gap"),
 (3, "monasterii fratres in virtutum profectibus", "fratres monasterii in profectibus virtutum", "367a", "fratres monasterii in profectibus virtutum", "136va", "", "same"),
 (3, "aliquantulum minorari", "aliquantulum morari", "367b", "aliquantulum morari", "136vb", "", "same"),
 (4, "siquidem olim Pelagiana", "siquidem pelagiana olim", "368a", "siquidem pelagiana olim", "136vb", "", "same"),
 (6, "Totmanno", "tudomanno, by correction", "368b", "tudomanno", "137ra", "", "same"),
 (7, "Mirabantur autem omnes", "Mirabantur autem", "368b", "Mirabantur autem", "137ra", "B2", "same"),
 (7, "efficacia virtutis", "efficatia veritatis", "368b", "efficatia veritatis", "137ra", "", "same"),
 (7, "Sed cum iam semina", "Sed cum semina", "368b", "Sed cum semina", "137ra", "", "same"),
 (10, "tale damnare coniugium", "tale dampnare constare, the last word half erased", "370a", "talem dampnare incestum", "137va", "", "gap"),
 (11, "detineris et vereor nimis, ne a recto itinere tali coniugio retarderis; legitur", "detineris. Legitur", "370a", "detineris. Legitur", "137va", "", "same"),
 (16, "sanguine tuo respersum", "sanguine tuo repercussum", "373a", "sanguine tuo repercussum", "138rb", "", "same"),
 (16, "Talia diu vociferans", "Talia vociferans", "373a", "Talia vociferans", "138rb", "", "same"),
 (18, "a propriis servis interemptum", "a propriis interemptum", "373b", "a propriis interemptum", "138rb", "", "same"),
 (18, "principatu deiectum", "a principatu deiectum", "373b", "a principatu eius deiectum", "138rb", "M", "same"),
 (19, "paternis in regnis latuit", "paternis latuit; insidiis added above", "374a", "patrem latuit", "138va", "", "gap"),
 (21, "Instante aurora", "Instante aura", "374b", "Instante hora", "138va", "", "gap"),
 (22, "Quod cum venerabilis sacerdos", "Quod cum venerabilis presbyter", "375a", "Quod cum venerabilis presbyter", "138vb", "", "same"),
 (22, "beati Kyliani", "beati martyris Kiliani", "375b", "beati martyris kyliani", "138vb", "", "same"),
]
# Where Brussels keeps what the Vatican copy has lost.
KEPT = [
 (10, "noluit tale prohibere coniugium", "noluit tale habere coniugium", "370a", "noluit tale prohibere coniugium", "137rb"),
 (13, "muneribus miserrimae executionis", "muneribus executionis", "371b", "muneribus miserrime executionis", "137vb"),
 (21, "ab incolis", "ab insulis", "375a", "ab incolis", "138va"),
]
# Words of the shorter Passion (c. 10) that stand in Brussels, c. 14, and in none of the others.
MINOR = [
 ("Eadem etenim nocte cum omni celeritate", "ibique terre eadem nocte cum omni celeritate mandati", "138ra"),
 ("sed et illorum capsae, crux et euangelium", "sacrique libri et illorum capse et crux et euangelium cum eis defossa sunt", "138ra"),
]
V = "https://digi.vatlib.it/iiifimage/MSS_Vat.lat.8565/Vat.lat.8565_%s.jp2/pct:%s/1500,/0/default.jpg"
PAIRS = [
 ("A sentence both have lost", "In print Kilian goes on: <i lang=\"la\">et vereor nimis, ne a recto itinere tali coniugio retarderis</i>, and I greatly fear that such a marriage may hold you back from the right road. Both copies step over it.",
  (V % ("0377_pa_0370", "15,78.7,29,3.2"), 1500, 221, "p. 370: <i lang=\"la\">illicitis nuptiis detineri[s]. Legitur enim</i>"), ("brussels-f137v-detineris.jpg", "f. 137v: <i lang=\"la\">quia illicitis nuptiis detineris. Legitur enim</i>")),
 ("Dawn, worn down", "Emmerich, Windberg and Linz have <i lang=\"la\">aurora</i>, dawn. The Vatican copy has <i lang=\"la\">aura</i>, a breeze. Brussels has <i lang=\"la\">hora</i>, the hour, which makes sense again.",
  (V % ("0381_pa_0374", "48,52.6,31,2.8"), 1500, 180, "p. 374: <i lang=\"la\">Instante aura cum iam gravitas illa</i>"), ("brussels-f138v-hora.jpg", "f. 138v: <i lang=\"la\">Instante hora cum iam gravitas illa</i>")),
 ("A sword struck, not spattered", "The killer sees a sword <i lang=\"la\">respersum</i>, spattered, with Kilian’s blood. These two copies have <i lang=\"la\">repercussum</i>, struck back, and both leave out <i lang=\"la\">diu</i> in the next words.",
  (V % ("0380_pa_0373", "21,37.9,31,4.4"), 1500, 282, "p. 373: <i lang=\"la\">sanguine tuo repercussum. Talia vociferans</i>"), ("brussels-f138r-repercussum.jpg", "f. 138r: <i lang=\"la\">sanguine tuo repercussum. Talia vociferans</i>")),
]
