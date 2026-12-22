"""Emmerich 1896, pp. 23-25: the close of the Passio maior, with his apparatus.

The primary datum. Transcribed from the page images at archive.org
(derheiligekilian00emmeuoft, scans n40-n42) on 22 December 2026, from the word
where Vat. lat. 8565, p. 375 takes up the text to the Amen. {n} marks his notes.
Two sets of note numbers are misplaced in print and stand here at the word the note
names: p. 24, nn. 24 and 25 (printed at sibi and fecerit), and p. 25, nn. 6, 7 and 8
(printed at publicitus, episcopalem and primus).

Each note: page, number, his words, the readings they give, and what the Vatican
page has at that place, read on the photograph the same day.
v: "text" = as Emmerich prints it; a list = the witnesses it reads with;
"alone" = a reading none of his witnesses is reported to have; "gap" = not legible.
"""
SIGLA = {
    "M": ("Munich, BSB, Clm 18955", "s. XI", "a leaf is missing: silent from apertis (c. 21) to praeerat (c. 22)"),
    "Bb": ("Bamberg, Staatsbibliothek, C. VI. 59 (probably the repertory’s Msc.Hist.139, which opens on the same leaf, f. 151v)", "s. XI", ""),
    "C": ("Karlsruhe, BLB, Aug. perg. 84", "s. X–XI", "largely destroyed by water"),
    "B1": ("Bern, Burgerbibliothek, Cod. 598", "s. XII", "shortens the ornament of the style"),
    "Ad": ("Admont, Stiftsbibliothek, Cod. 393", "s. XII", ""),
    "B2": ("Bern, Burgerbibliothek, Cod. 111", "s. XII–XIII", "begins in c. 6"),
    "W": ("Würzburg, UB, Wirceburgensis 10, a lectionary", "s. XIII", "ends in c. 9: silent here"),
}

TEXT = """
@23 §21 obtutum,{33} apertis{34} oculis nihil vidit. Intelligens tamen{35} quod sibi somnium{36} praetulerit vaticinium caecitatis ac temeritatem
@24 suam ad oculos mentis{1} revocans, puerorum praeconia praesagium{2} intellexit divinae operationis. Tunc flens et eiulans coepit dolere non tantum caecitatem corporis quam praesumptionem mentis. Hinc{3} ab incolis{4} loci illius, in quo morabatur, sciscitari{5} coepit, quis fuerit Kylianus, cuius laudes etiam puerilis lingua{6} fatebatur.
§22 Interea{7} affuit quidam rusticus,{8} qui quamvis dignitatem historiae persequi{9} non posset,{10} materiam tamen facti verbis, quibus valuit, patefecit dicens: Ex longinquis Kylianum{11} partibus advenisse fidemque christianae religionis habitatoribus ipsius provinciae ostendisse muliebrique fraude exstinctum ignorantia simul{12} vulgi{13} temporisque interstitio{14} aliquantulum{15} oblivione{16} interlitum. Quod cum venerabilis sacerdos audisset, inquisita martyrum sepultura,{17} se illuc deducendum poposcit ibique orationibus atque vigiliis{18} instanter poscebat, ut intercessione venerabilis martyris sociorumque eius sibi Dominus amissum redderet lumen,{19} damnans in se ignorantiam discretionis temeritatemque sermonis. Tandem{20} beneficiis sanctorum recepto lumine non cessabat publice pandere, quibus poterat, facta in se miracula divinae operationis, adeo ut venerabilem archipraesulem Bonifacium,{21} qui tunc Magontiae{22} praeerat ecclesiae,{23} adiens, quanta sibi{25} fecerit{24} Deus meritis beati{26} Kyliani sociorumque eius, diligenti narratione prosequeretur.
§23 Erat autem idem Atalongus fama et moribus non ignobilis ideoque non solum sancto viro Bonifacio,{27} verum etiam omnibus recta fateri videbatur. Ex eo itaque{28} tempore investigabat{29} archipraesul venerabilissimus,{30} qualiter oppidum,{31} ubi sanctorum corpora posita erant, episcopali dignitate sublimaret.{32}
@25 Et quia ad finem huius{1} operis tendimus, hic terminum narrationis{2} ponamus.{3} Qualiter{4} autem venerabilis Burchardus{5} pontifex publicitus{7} episcopalem{8} sedem Wirziburg{6} primus promeruit,{9} et quomodo martyrum corpora de loco, ubi{10} indecenter posita fuerant,{11} sustulerit,{12} in vita ipsius,{13} prout poterimus, manifestare curabimus ad laudem et gloriam Domini nostri Jesu Christi, qui cum Patre et Spiritu Sancto vivit et regnat Deus{14} per infinita saecula saeculorum. Amen.{15}
"""

T = "text"
NOTES = [
 (23, 33, "obtutum luminis BbB1B2", [("obtutum luminis", "Bb B1 B2")], ["Bb", "B1", "B2"], "obtutum luminis", "obtutum lu- closes p. 374; -minis opens p. 375"),
 (23, 34, "in M deest folium cap. XXI „apertis - praeerat“ cap. XXII", [], T, "apertis", ""),
 (23, 35, "tandem l. tamen B2", [("tandem", "B2")], T, "tamen", ""),
 (23, 36, "somnum B1B2", [("somnum", "B1 B2")], T, "somnium", ""),
 (24, 1, "mentis oculos B2; ante oculos mentis B1", [("mentis oculos", "B2"), ("ante oculos mentis", "B1")], ["B2"], "ad mentis oculos", ""),
 (24, 2, "praeconio praesagum Bb", [("praeconio praesagum", "Bb")], ["Bb"], "praeconio praesagium", "praeconio with Bb, praesagium with the text; the i is added above and the o rewritten in darker ink"),
 (24, 3, "tunc B2", [("tunc", "B2")], T, "Hinc", ""),
 (24, 4, "ab acolis B1", [("ab acolis", "B1")], "alone", "ab insulis", ""),
 (24, 5, "suscitari B1", [("suscitari", "B1")], T, "sciscitari", "by correction: sci is written above, over altered letters"),
 (24, 6, "puerilis lingua etiam C", [("puerilis lingua etiam", "C")], T, "etiam puerilis lingua", ""),
 (24, 7, "Interim Ad", [("Interim", "Ad")], T, "Interea", ""),
 (24, 8, "d. B1", [("omitted", "B1")], T, "rusticus", ""),
 (24, 9, "ita CBbB2", [("persequi", "C Bb B2")], "corrected", "prosequi", "first persequi, as printed; a stroke in darker ink turns per into pro"),
 (24, 10, "posse B2; potuit Ad", [("posse", "B2"), ("potuit", "Ad")], T, "posset", ""),
 (24, 11, "Kylianum ex longinquis B1", [("Kylianum ex longinquis", "B1")], ["B1"], "Kilianum ex longinquis", ""),
 (24, 12, "simul II m Ad", [("simul, by a second hand", "Ad")], T, "simul", ""),
 (24, 13, "volgi B1", [("volgi", "B1")], T, "vulgi", ""),
 (24, 14, "intervallo BbAd", [("intervallo", "Bb Ad")], T, "interstitio", ""),
 (24, 15, "aliquantulum B2", [("aliquantulum", "B2")], T, "aliquantulum", "the note repeats the word of the text"),
 (24, 16, "oblivioni B1", [("oblivioni", "B1")], ["B1"], "oblivioni", ""),
 (24, 17, "sepulchra Bb", [("sepulchra", "Bb")], T, "sepultura", ""),
 (24, 18, "vigiliis et orationibus B1", [("vigiliis et orationibus", "B1")], T, "orationibus atque vigiliis", ""),
 (24, 19, "lumen redderet Ad", [("lumen redderet", "Ad")], T, "redderet lumen", ""),
 (24, 20, "laudem beneficiis l. tandem Bb", [("laudem beneficiis", "Bb")], T, "Tandem beneficiis", ""),
 (24, 21, "bonefatium B2", [("bonefatium", "B2")], T, "bonefacium", "a spelling of the name; compare B2"),
 (24, 22, "mogonciae C; mogontiae (n ead. man.) Bb; magonciae B1; maguncie B2; mogontie Ad", [("mogonciae", "C"), ("mogontiae", "Bb"), ("magonciae", "B1"), ("maguncie", "B2"), ("mogontie", "Ad")], T, "magontię", ""),
 (24, 23, "ecclesiis B2", [("ecclesiis", "B2")], T, "ecclesiae", ""),
 (24, 24, "fecerat B2; fecerit sibi M", [("fecerat", "B2"), ("fecerit sibi", "M")], T, "sibi fecerit", ""),
 (24, 25, "„sibi“ d. Ad", [("sibi omitted", "Ad")], T, "sibi fecerit", ""),
 (24, 26, "sancti B1", [("sancti", "B1")], T, "beati martyris", "martyris is the Vatican copy's alone"),
 (24, 27, "„bonifacio“ d. B2", [("omitted", "B2")], T, "bonefatio", "the first o corrected, with o written above"),
 (24, 28, "„eo itaque“ d. B2", [("eo itaque omitted", "B2")], "alone", "Ex eo tempore itaque", ""),
 (24, 29, "vestigabat C; vestigat Bb; cupiebat B1", [("vestigabat", "C"), ("vestigat", "Bb"), ("cupiebat", "B1")], T, "investigabat", ""),
 (24, 30, "venerabillimus M; venerabilis B1B2", [("venerabillimus", "M"), ("venerabilis", "B1 B2")], T, "venerabilissimus", ""),
 (24, 31, "opidum CB1B2", [("opidum", "C B1 B2")], T, "oppidum", ""),
 (24, 32, "sublimare B1", [("sublimare", "B1")], T, "sublimaret", ""),
 (25, 1, "„huius operis“ d. B1", [("huius operis omitted", "B1")], T, "huius operis", ""),
 (25, 2, "„narrationis“ d. B1", [("omitted", "B1")], T, "narrationis", ""),
 (25, 3, "inponamus M", [("inponamus", "M")], T, "ponamus", ""),
 (25, 4, "„Qualiter“ (-usque in finem) d. B2", [("all that follows omitted", "B2")], T, "Qualiter … Amen", "the Vatican copy has the whole sentence"),
 (25, 5, "purchardus Ad", [("purchardus", "Ad")], T, "burchardus", ""),
 (25, 6, "primus episcopalem sedem wirziburc B1; wirzeburc Bb; uuirziburc M; wirzburc Ad.", [("primus episcopalem sedem wirziburc", "B1"), ("wirzeburc", "Bb"), ("uuirziburc", "M"), ("wirzburc", "Ad")], T, "uuirziburg", "primus stands after the name, as in the text"),
 (25, 7, "„publicitus“ d. B1", [("publicitus omitted", "B1")], "gap", "[…]", "the space between pontifex and episcopalem is rubbed"),
 (25, 8, "pontificalem Ad", [("pontificalem", "Ad")], T, "episcopalem", ""),
 (25, 9, "promeruerit Ad", [("promeruerit", "Ad")], T, "promeruit", ""),
 (25, 10, "in quo M", [("in quo", "M")], T, "ubi", ""),
 (25, 11, "erant Ad", [("erant", "Ad")], "alone", "fuerint", ""),
 (25, 12, "sustulerint M", [("sustulerint", "M")], T, "sustulerit", ""),
 (25, 13, "ipsa M; „in vita ipsius“ d. B1", [("ipsa", "M"), ("in vita ipsius omitted", "B1")], T, "in vita ipsius", ""),
 (25, 14, "„Deus“ d. B1", [("Deus omitted", "B1")], T, "Deus", ""),
 (25, 15, "ponamus ipso adiuvante, qui in trinitate perfecta vivit et regnat Deus per infinita saecula saeculorum Amen B2.", [("ponamus ipso adiuvante, qui in trinitate perfecta vivit et regnat Deus per infinita saecula saeculorum Amen", "B2")], T, "ad laudem … Amen", ""),
]

# Three manuscripts Emmerich did not use, read on their libraries' photographs, 22 December 2026.
# Spelling as written; abbreviations expanded.
MORE = {
    "Wi": {"name": "Windberg", "shelfmark": "Munich, BSB, Clm 22242", "date": "s. XII", "folios": "f. 25r–29r", "read": "f. 28v–29r", "origin": "Windberg, Lower Bavaria",
           "view": "https://daten.digitale-sammlungen.de/bsb00110061/image_63", "rights": "Public Domain Mark 1.0",
           "text": "obtutus luminis apertis oculis nichil vidit. Intelligens tamen quod sibi somnium pretulerit vaticinium cecitatis ac temeritatem suam ad mentis oculos revocans puerorum preconia presagium intellexit divine operationis. Tunc flens et heiulans cepit dolere non tantum cecitatem corporis quam presumptionem mentis. Hinc ab incolis loci illius in quo morabatur sciscitari cepit quis fuerit kylianus cuius laudes etiam puerilis lingua fatebatur. Interea affuit quidam rusticus qui quamvis dignitatem historie prosequi non posset materiam tamen facti verbis quibus valuit patefecit dicens kylianum ex longinquis partibus advenisse fidemque christiane religionis habitatoribus ipsius provintie ostendisse muliebrique fraude extinctum ignorantia simul vulgi temporisque intersticio aliquantulum oblivione interlitum. Quod cum venerabilis sacerdos audivisset inquisita martyrum sepultura se illuc deducendum poposcit ibique orationibus atque vigiliis instanter poscebat ut intercessione venerabilis martyris sociorumque eius sibi dominus amissum redderet lumen dampnans in se ignorantiam discretionis temeritatemque sermonis. Tandem beneficiis sanctorum recepto lumine non cessabat publice pandere quibus poterat facta in se miracula divine operationis adeo ut venerabilem archipresulem bonifatium qui tunc mogontie preerat ecclesie adiens quanta fecerit sibi deus meritis beati kyliani sociorumque eius diligenti narratione prosequeretur. Erat autem idem attalongus fama et moribus non ignobilis ideoque non solum sancto viro bonifacio verum etiam omnibus recta fateri videbatur. Ex eo itaque tempore investigabat archipresul venerabillimus qualiter oppidum ubi sanctorum corpora posita erant episcopali dignitate sublimaret. Et quia ad finem huius operis tendimus hic terminum narrationis ponamus. Qualiter autem venerabilis burchardus pontifex publicitus episcopalem sedem wirziburch primus promeruit et quomodo martyrum corpora de loco ubi indecenter posita fuerant sustulerit in vita ipsius prout poterimus manifestare curabimus ad laudem et gloriam domini nostri ihesu christi qui cum patre et spiritu sancto vivit et regnat deus per infinita secula seculorum amen"},
    "Li": {"name": "Linz", "shelfmark": "Linz, Oberösterreichische Landesbibliothek, Hs. 378", "date": "s. XIII", "folios": "f. 146v–152r", "read": "f. 151v–152r", "origin": "Baumgartenberg, Upper Austria",
           "view": "https://digi.landesbibliothek.at/viewer/image/378/305/", "rights": "CC BY-SA 3.0 AT",
           "text": "obtutum luminis apertis oculis nichil vidit. intelligens tamen quod sibi somnium pretulerit vaticinium cecitatis ac temeritatem suam ad mentis oculos revocans puerorum preconia presagium intellexit divine operationis. Tunc flens et eiulans cepit dolere non tantum cecitatem corporis quam presumptionem mentis. Hinc ab incolis loci illius in quo morabatur sciscitari cepit quis fuerit kylianus cuius laudes etiam puerilis lingua fatebatur. Interea affuit quidam rusticus qui quamvis dignitatem historie prosequi non posset materiam tamen facti verbis quibus valuit patefecit dicens kylianum ex longinquis partibus advenisse fidemque christiane religionis habitatoribus ipsius provincie ostendisse muliebrique fraude extinctum ignorancia simul vulgi temporisque intersticio aliquantulum oblivione interlitum. Quod cum venerabilis sacerdos audivisset inquisita martirum sepultura se illuc deducendum poposcit ibique orationibus atque vigiliis instanter poscebat ut intercessione venerabilis martiris sociorumque eius sibi dominus amissum redderet lumen dampnans in se ignorantiam discretionis temeritatemque sermonis. Tandem beneficiis sanctorum recepto lumine non cessabat publice pandere quibus poterat facta in se miracula divine operationis adeo ut venerabilem archipresulem bonifacium qui tunc magontine preerat ecclesie audiens quanta sibi fecerit deus meritis beati kyliani sociorumque eius diligenti narratione prosequeretur. Erat autem atalongus fama et moribus non ignobilis ideoque non solum sancto viro bonifacio verum etiam omnibus recta fateri videbatur. Ex eo itaque tempore investigabat archipresul venerabilissimus qualiter oppidum ubi sanctorum corpora posita erant episcopali dignitate sublimaret. Et quia ad finem huius operis tendimus hic terminum narrationis ponamus. Qualiter autem venerabilis burchardus pontifex pollicitus episcopalem wirzburc primus sedem promeruit et quomodo martirum corpora de loco ubi indecenter posita fuerant sustulerit in vita ipsius prout poterimus manifestare curabimus ad laudem et gloriam domini nostri ihesu christi qui vivit et regnat in secula seculorum amen"},
    "Br": {"name": "Brussels", "shelfmark": "Brussels, KBR, ms. 9290", "date": "s. XII", "folios": "f. 136v–139r", "read": "f. 138v–139r", "origin": "Saint-Laurent, Liège",
           "view": "https://uurl.kbr.be/1878570", "rights": "CC0 1.0",
           "text": "obtutum luminis apertis oculis nihil vidit. Intelligens tamen quod sibi somnium pretulerit vaticinium cecitatis ac temeritatem suam ad mentis oculos revocans preconia puerorum presagium intellexit divine operationis. Tunc flens et eiulans cepit dolere non tantum cecitatem corporis quam presumptionem mentis. Hinc ab incolis loci illius in quo morabatur sciscitari cepit quis fuerit kylianus cuius laudes etiam puerilis lingua fatebatur. Interea affuit quidam rusticus qui quamvis dignitatem historie prosequi non posset materiam tamen facti verbis quibus valuit patefecit dicens kylianum ex longinquis partibus advenisse fidemque christiane religionis habitatoribus provincie ipsius ostendisse muliebrique fraude extinctum ignorantia simul vulgi temporisque interstitio aliquantum oblivione interlitum. Quod cum venerabilis presbyter audisset inquisita martyrum sepultura se illic deduci poposcit ibique orationibus atque vigiliis instanter poscebat ut intercessione venerabilis martyris sociorumque eius sibi dominus amissum redderet lumen dampnans in se ignorantiam discretionis temeritatemque sermonis. Tandem beneficiis sanctorum recepto lumine non cessabat publice pandere quibus poterat facta in se miracula divine operationis adeo ut venerabilem archipresulem bonefacium qui tunc mogontie preerat ecclesie adiens quanta sibi fecerit dominus meritis beati martyris kyliani sociorumque eius diligenti narratione prosequeretur. Erat autem idem atalogus fama et moribus non ignobilis ideoque non solum sancto viro bonefacio verum etiam omnibus vera fateri videbatur. Ex eo itaque tempore investigabat archipresul venerabilis qualiter oppidum ubi sanctorum corpora posita erant episcopali dignitate sublimaret. Quomodo autem huius intentionis votum ad dignum effectum perduxerit et quomodo beatus burchardus ipso annitente ipsam sedem episcopatus primus initiaverit et quomodo martyrum corpora idem burchardus de loco ubi indecenter posita fuerant sustulerit prout potuerimus manifestabimus"},
}

# Where the Vatican copy or one of the three leaves Emmerich's wording: his words, then V, Wi, Li, Br.
# "=" means as printed. Each quoted reading is checked against the texts above by build_maior.py.
PLACES = [
 ("obtutum", "obtutum luminis", "obtutus luminis", "obtutum luminis", "obtutum luminis"),
 ("ad oculos mentis", "ad mentis oculos", "ad mentis oculos", "ad mentis oculos", "ad mentis oculos"),
 ("puerorum praeconia", "puerorum praeconio", "=", "=", "preconia puerorum"),
 ("ab incolis", "ab insulis", "=", "=", "="),
 ("persequi", "prosequi", "prosequi", "prosequi", "prosequi"),
 ("Ex longinquis Kylianum", "Kilianum ex longinquis", "kylianum ex longinquis", "kylianum ex longinquis", "kylianum ex longinquis"),
 ("ipsius provinciae", "=", "=", "=", "provincie ipsius"),
 ("aliquantulum", "=", "=", "=", "aliquantum"),
 ("oblivione", "oblivioni", "=", "=", "="),
 ("sacerdos", "presbyter", "=", "=", "presbyter"),
 ("audisset", "audivisset", "audivisset", "audivisset", "="),
 ("illuc deducendum", "=", "=", "=", "illic deduci"),
 ("Bonifacium", "bonefacium", "bonifatium", "=", "bonefacium"),
 ("adiens", "=", "=", "audiens", "="),
 ("sibi fecerit", "=", "fecerit sibi", "=", "="),
 ("Deus meritis", "=", "=", "=", "dominus meritis"),
 ("beati Kyliani", "beati martyris Kiliani", "=", "=", "beati martyris kyliani"),
 ("idem Atalongus", "=", "=", "atalongus, without idem", "idem atalogus"),
 ("recta", "=", "=", "=", "vera"),
 ("eo itaque tempore", "eo tempore itaque", "=", "=", "="),
 ("venerabilissimus", "=", "venerabillimus", "=", "venerabilis"),
 ("Et quia … ponamus", "=", "=", "=", "left out"),
 ("publicitus", "[…]", "=", "pollicitus", "recast"),
 ("sedem Wirziburg primus", "=", "=", "wirzburc primus sedem", "recast"),
 ("fuerant", "fuerint", "=", "=", "="),
 ("in vita ipsius", "=", "=", "=", "left out"),
 ("prout poterimus, manifestare curabimus", "=", "=", "=", "prout potuerimus manifestabimus"),
 ("qui cum Patre … saeculorum", "=", "=", "qui vivit et regnat in secula seculorum", "left out: the Life follows"),
]

STRIPS = [
 ("windberg-f29r-publicitus.jpg", 1209, 305, "Windberg, f. 29r. <i lang=\"la\">pontifex publicitus episcopalem sedem</i>: the word that is rubbed in the Vatican copy.", "Munich, BSB, Clm 22242. Public domain."),
 ("linz-f152r-pollicitus.jpg", 1209, 151, "Linz, f. 152r. <i lang=\"la\">pontifex pollicitus episcopalem</i>: “having promised”.", "Linz, OÖ Landesbibliothek, Hs. 378. CC BY-SA 3.0 AT."),
 ("brussels-f138v-presbyter.jpg", 1208, 160, "Brussels, f. 138v. <i lang=\"la\">venerabilis presbyter audisset</i>: <i lang=\"la\">presbyter</i>, as in the Vatican copy.", "Brussels, KBR, ms. 9290. CC0."),
 ("brussels-f138v-martyris.jpg", 1208, 187, "Brussels, f. 138v. <i lang=\"la\">meritis beati martyris kyliani</i>, as in the Vatican copy.", "Brussels, KBR, ms. 9290. CC0."),
 ("brussels-f138v-promise.jpg", 1208, 405, "Brussels, f. 138v. The promise recast: <i lang=\"la\">et quomodo martyrum corpora idem burchardus de loco ubi</i>, the words that open the Life at Namur.", "Brussels, KBR, ms. 9290. CC0."),
]

# Vatican readings that Emmerich has no note for.
UNNOTED = [
 ("sacerdos", "presbyter", "V375a19"), ("audisset", "audivisset", "V375a20"),
 ("beati Kyliani", "beati martyris Kiliani", "V375b4"),
]

# The sentence that promises the Life, witness by witness.
SEAM = [
 ("As Emmerich prints it", "Qualiter autem venerabilis Burchardus pontifex publicitus episcopalem sedem Wirziburg primus promeruit, et quomodo martyrum corpora … sustulerit, in vita ipsius, prout poterimus, manifestare curabimus", "Munich and Admont differ in single words. For Karlsruhe and Bamberg he notes only a spelling of Würzburg, in Bamberg.", "Emmerich 1896, p. 25"),
 ("Vatican, Vat. lat. 8565", "Qualiter autem venerabilis Burchardus pontifex […] episcopalem sedem Wuirziburg primus promeruit, et quo modo martyrum corpora de loco ubi indecenter posita fuerint sustulerit, in vita ipsius prout poterimus manifestare curabimus", "Whole, with a rubbed space where publicitus stands in print. The Life follows on the same page.", "photograph, p. 375b, ll. 16–22"),
 ("Windberg, Clm 22242", "Qualiter autem venerabilis burchardus pontifex publicitus episcopalem sedem wirziburch primus promeruit … in vita ipsius prout poterimus manifestare curabimus", "Whole, with publicitus written out. The next text is another saint’s.", "photograph, f. 29r"),
 ("Linz, Hs. 378", "Qualiter autem venerabilis burchardus pontifex pollicitus episcopalem wirzburc primus sedem promeruit …", "Pollicitus, having promised, where the others have publicitus, publicly. The Passion of St Vitus follows.", "photograph, f. 152r"),
 ("Bern 598 (B1)", "… Burchardus pontifex primus episcopalem sedem Wirziburc promeruit …", "No publicitus, no in vita ipsius: the promise loses its pointer to the Life.", "Emmerich 1896, p. 25, nn. 6, 7, 13"),
 ("Bern 111 (B2)", "hic terminum narrationis ponamus ipso adiuvante, qui in trinitate perfecta vivit et regnat Deus …", "The promise is gone. The Passion ends at ponamus.", "Emmerich 1896, p. 25, nn. 4, 15"),
 ("Namur 53 (N)", "Et quomodo martyrum corpora idem Burchardus de loco ubi indecenter posita fuerant sustulerit, prout potuerimus manifestabimus", "The second half of the sentence opens the Life, in place of its prologue.", "Barlava 2005, p. 105, note b"),
 ("Brussels, ms. 9290", "Quomodo autem huius intentionis votum ad dignum effectum perduxerit, et quomodo beatus burchardus ipso annitente ipsam sedem episcopatus primus initiaverit, et quomodo martyrum corpora idem burchardus de loco ubi indecenter posita fuerant sustulerit, prout potuerimus manifestabimus. Hic venerabilis burchardus anglorum genere nobilis …", "The whole promise is recast and runs without a break into the Life. Barlava found that this book was copied from Namur, so it probably shows how the Passion ends there too.", "photograph, f. 138v–139r; Barlava 2005, p. 40"),
]

# What only the parchment can settle.
PARCHMENT = [
 ("V375b17", "What stood between pontifex and episcopalem?", "The space is about 211 pixels on the scan; episcopalē beside it, ten letters with its last one abbreviated, takes about 182. A word of the length of publicitus fits. Windberg has publicitus here; Linz has pollicitus, which would fit as well.", "Any stroke above or below the line. Both words begin with p; the second letter, u or o, and the third, b or l, tell them apart; whether the surface is scraped or only stained; the other side of the leaf, p. 376; ultraviolet or raking light, if the Library allows it."),
 ("V375a4", "Praeconio, or praeconia corrected?", "The i is added above the line and the o is rewritten in darker ink over a rubbed ground. As it stands the reading joins Bamberg.", "The letter under the o."),
 ("V375a3", "Is suam rewritten?", "The word and the strokes over it are darker than the rest of the line, beside the same rubbed patch as line 4.", "Whether the first ink survives beneath, and whether lines 3 and 4 were retouched together."),
 ("V375a8", "What did the scribe first write for sciscitari?", "Sci stands above the line over altered letters. Bern 598 has suscitari.", "The letters under the correction."),
 ("V375b9", "Is one corrector at work through the page?", "The o above bonefatio, the two dots that cancel the n of videbantur in line 10, and the changes in column a. In line 12 of that column a darker stroke turns persequi into prosequi, the reading of Windberg, Linz and Brussels.", "Ink colour and pen under one light."),
 ("V375b25", "What is the first word of the red heading?", "Barlava prints Vita. On the photograph the first letters are mostly rubbed away.", "The surviving red, and whether the heading was fitted into space left for it."),
 ("V375b27", "Did the scribe treat the Life as a new work?", "The heading calls it the Life of the same martyrs, and the text begins Et si where other copies have sic.", "Ruling, spacing and the large initial, compared with the opening on p. 366."),
]
