# Passio maior — verification queue

The *maior* has no MGH edition. Its critical edition has begun here with the
closing chapter ([collation/](collation/README.md); earlier printings in
[editions.md](editions.md)). The only continuous Latin text of it held here is a modern
conflation ([CONFLATION-NOTICE.md](CONFLATION-NOTICE.md)). This queue is the
route from there to a text of the authentic work, in the order the steps depend
on one another. Opened in version 1.0 (10 December 2026).

---

### 1. Transcribe Emmerich's apparatus to the *maior*, pp. 11–25

Emmerich prints the authentic *maior* — prologue *Sanctorum martyrum certamina*,
narrative incipit *Beatus Kylianus, Scotorum genere nobilibus ortus parentibus*
— at pp. 11–25, with an apparatus naming his witnesses [@emmerich1896, pp. 11–25].
The page images are public (archive.org, `derheiligekilian00emmeuoft`, the scan
already linked page by page from [docs/reader.html](../../docs/reader.html)).

- [x] The close, pp. 23 (end)–25: text and 51 notes, from the page images,
      22 December 2026, set word by word beside Vat. lat. 8565, p. 375:
      [collation/](collation/README.md).
- [ ] Transcribe every apparatus entry on pp. 11–25 **from the page images**,
      verbatim, as was done for the *minor* on pp. 3–10
      ([../passio-minor/collation/](../passio-minor/collation/README.md)), and
      run the same parser to produce variants, matrices and TEI.
- [ ] Transcribe the printed text itself, so the archive holds the authentic
      *maior* as a working text (class E2) beside the conflation.

The OCR text in `docs/reader.html` is not a substitute. On the *minor* the OCR
layer read V as F and M² as "ilf", and attributed two readings to M² where the
page shows dozens.

### 2. Emmerich's witnesses to the *maior*

Read on the page image of p. 11, 22 December 2026:

| Siglum | Witness as Emmerich gives it | Date |
|---|---|---|
| M | Monacensis 18955 (Munich, BSB, Clm 18955) | s. XI |
| Bb | Bambergensis C. VI. 59, f. 151b–154b | s. XI |
| C | Carlsruhensis, Reichenau LXXXIIII (Karlsruhe, BLB, Aug. perg. 84) | s. X–XI |
| B1 | Bernensis 598, f. 190b–197a | s. XII |
| Ad | Admontensis 393 | s. XII |
| B2 | Bernensis 111, *mutilus ab initio* (begins in c. 6) | s. XII/XIII |
| W | Wirceburgensis 10, a lectionary, f. 84–85, ends in c. 9 | s. XIII |

- [x] The list confirmed from the page image.
- [ ] Enter it in a witness file on
      the model of [../passio-minor/witness-concordance.json](../passio-minor/witness-concordance.json),
      against the 34 manuscripts of the current repertory [@gq-5446].
- [ ] **Identify Emmerich's W.** If his *Wirceburgensis 10* is Würzburg UB
      M.p.th.f.m. 10, which [witnesses.md](witnesses.md) records as burned in the
      Second World War, then Emmerich's apparatus is the only surviving record of
      that manuscript's readings, and step 1 is the only way to recover them.

### 3. Begin with Dublin

- [x] Meanwhile, three manuscripts Emmerich did not use were read for the last
      chapter on 22 December 2026: Windberg (Clm 22242), Linz (Hs. 378) and
      Brussels (KBR 9290). The other chapters were compared the same day; the
      Vatican copy and Brussels share 19 places. Next online: Düsseldorf C 10b, Paris lat. 5278, Clm 23846.

- [ ] Dublin, National Library of Ireland, 19375, pp. 17–41 [@gq-5446] —
      possibly Stephen of Novara's autograph, and the manuscript on which
      Hoffmann's argument for shared authorship with the older Burchard life
      rests [@hoffmann2006]. Emmerich did not use it. It is the first
      manuscript to collate against his text.

### 4. Set the *maior* against the *minor*, line by line

- [ ] Once steps 1–3 give an authentic text, align it with the *minor*
      clause by clause. That is what would settle the attribution to Stephen
      of Novara on textual rather than circumstantial grounds
      ([editions.md](editions.md)), and it would also show which of the
      conflation's [maior] passages are genuine.

### 5. The neighbouring BHL numbers

- [ ] The [multilingual dossier](../../scholarship/multilingual-dossier.txt)
      identifies BHL 4662 as Johannes de Lauterbach's *Vita metrica* and lists
      4660a, 4663 and 4663a as later reworkings [@gq-3077]. The *BHL* itself has
      not been consulted [@bhl]; confirm before citing the wider range.


## 12 December 2026 — direct-image opening pilot

- [x] Read the rubric and selected prologue opening on Vat. lat. 8565, p. 366, scan 0373, in two archived study captures. The opening reads *Sanctorum certamina quociens ad memoriam redeunt*, compared with the repertory/printed incipit *Sanctorum martyrum certamina*.
- [x] Compare selected opening phrases in the three Palatine abbreviated texts, preserving their distinct genre and witness status.
- [ ] Transcribe the complete maior and collate across its witnesses. The captures do not contain the full text.

[Read the image-linked pilot](../passio-minor/collation/boniface-discovery-and-raising.md#direct-image-opening-comparison--12-december-2026).
