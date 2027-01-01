> ⚛️ **[NEW · Φ₄ QUANTUM CIRCUIT THEATER](https://nicholaskouns-create.github.io/qsvt-phi4/)** — Full 125D Clebsch–Gordan → 250D QSP → 500D two-ancilla LCU circuit · [Interactive instrument](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/qsvt-phi4-circuit/) · [Exact derivation + executable 14-check certificate](https://github.com/nicholaskouns-create/E47-Kartekeya/tree/main/research/e47/qsp_phi4). E0 algebra / E1 NumPy; hardware not asserted.

# Kiliani

> **Version 1.0.0** · 10 December 2026 · [How to cite](#how-to-cite) ·
> **Licence:** [All rights reserved](LICENSE) for owned original material. No new
> reuse permission. Earlier licences and third-party/public-domain rights remain
> unaffected.
>
> **Proof files are open:** the Lean and Coq proofs here are licensed under [Apache 2.0](LICENSE-PROOFS). Use them, share them and build on them.

The critical edition of the two medieval *Passiones* of St Kilian of Würzburg, the
history of their transmission, and the Würzburg cult — with the Killion–Kouns
family archive that grew up around them kept beside it as a companion volume.

Assembled by Nicholas Shane Kouns. The paradigm this work sits beside carries his
mother's name, Anna Rose Killion Kouns (1931–2015), and so does this archive.

---

## What this collection asserts

That two Latin hagiographic works survive concerning Kilian, Colonatus and
Totnan — the *Passio minor* (BHL 4660) and the *Passio maior* (BHL 4661) — and
that their text, their manuscripts, their printed editions and their modern
scholarship can be recorded accurately.

That an Irish or Irish-associated missionary remembered as Kilian, with two
companions, was active near Würzburg before the diocese was organised, came into
conflict with the ducal household, and died violently. That Burchard, the first
bishop of Würzburg, translated relics venerated as theirs, traditionally in 752.
That the cult was established in the Carolingian period and became the
institutional self-understanding of the see.

That the Augsburg Kilian family were real goldsmiths and engravers, documented in
civic, guild and museum records from the sixteenth century. That the Cuntze /
Kuntze / Kouns family were real Siegerland ironworkers who entered Virginia with
the Germanna migration of 1714. That the two lines meet in twentieth-century
Kentucky.

---

## How the collection is arranged

The arrangement is the argument. Each directory is a different evidence class,
and nothing crosses the walls between them without saying so.

**Volume I — the critical edition**

| Directory | Holds | Evidence class |
|---|---|---|
| [`texts/`](texts/) | The Latin texts and facing translations, with apparatus, witnesses, the [conspectus siglorum](texts/passio-minor/conspectus-siglorum.md) and editions | Medieval sources and working editions of them |
| [`recensions/`](recensions/) | The history of this archive's own editions — what was printed, what was wrong, what was corrected | Editorial history |
| [`scholarship/`](scholarship/) | Research reports, the review of the working edition, bibliography and [`references.bib`](scholarship/references.bib) | Secondary literature |
| [`saints/`](saints/) | The **other** saints named Kilian — Aubigny, Iona | Medieval sources and scholarship |
| [`cult/`](cult/) | Relics, pilgrimage, the Kilian Gospels, dedications worldwide | Institutional and material record |

**Volume II — companion, not part of the dossier**

| Directory | Holds | Evidence class |
|---|---|---|
| [`family/`](family/) | *Iron and Gold*: the maternal Killion and paternal Kouns lines, graded by confidence; the Augsburg artistic corpus | Genealogical record, mixed confidence, explicitly labelled |

**Beside both volumes**

| Directory | Holds | Evidence class |
|---|---|---|
| [`interpretive/`](interpretive/) | The KKP-R factual monograph, the Dynastic Memory dossier and `quantum-theology/` | — |
| [`devotional/`](devotional/) | Modern devotional and canonical-procedure instruments concerning the living cult | Models, templates and compiled norms |
| [`docs/`](docs/) | The published site, and the [proposed 2027 residency dossier](docs/vatican-study/README.md) | Presentation of the volumes above |
| [`tools/`](tools/) | The build that generates the derived tables, and the acquisition and site tools | Infrastructure |

[`STATUS.md`](STATUS.md) gives the editorial status of every file. Its tables are
generated from [`catalogue.toml`](catalogue.toml), which also records who produced
each document; the build fails if any file is left out of it.

## The surname

**Polygenetic.** Irish Killian and Killion descend from **Ó Cillín / Ó Cilleáin**,
a diminutive of *Ceallach*; German **Kilian** from the saint's name used as a
baptismal name, which spread through Franconia *because* of the Würzburg cult.
Two unrelated roots, one spelling. Bearers of the name were never one kin group
and were never expected to be — which is how a chain of the name crosses fourteen
centuries without a chain of bodies. See [family/surname.md](family/surname.md).

## The texts

- **[*Passio minor*](texts/passio-minor/)** — BHL 4660. The earlier continuous
  narrative. Latin and English in parallel, with eight textual notes, a witness
  list, a conspectus siglorum, an edition list, Emmerich's apparatus as data and
  an open verification queue.
- **[*Passio maior*](texts/passio-maior/)** — BHL 4661. The tenth-century
  expansion. The bilingual text in this archive is **a modern conflation, not the
  medieval work**; the reason is set out in
  [CONFLATION-NOTICE.md](texts/passio-maior/CONFLATION-NOTICE.md) and the file is
  labelled accordingly. Its own [verification queue](texts/passio-maior/verification-queue.md)
  sets out the route to a text of the authentic work.

Cite the *Passio minor* from Levison, *MGH Scriptores rerum Merovingicarum* 5
(Hannover, 1910). Nothing in this repository is a substitute for that edition.

## There is more than one Saint Kilian

At least three bearing the name have a documented cult, and devotional sources
routinely merge them:

| Saint | Died | Feast |
|---|---|---|
| **Kilian of Würzburg** | trad. 689 | 8 July |
| **Kilian (Chillien) of Aubigny** | c. 670 | 13 November |
| **Cillíne Droichtech of Iona** | 752 | 3 July |

The *Passio minor* says its subject "was called by another name": *Kilianus* in
Levison's text, but **Chilianus** in Emmerich's and in two of Levison's witnesses
(2b, St Gallen 566; 2c, Vienna 430) — which is the Aubigny saint's own name. See
[`saints/`](saints/).

## Open questions

This archive keeps its unresolved problems in the open rather than tidying them
away. The standing ones are:

- **The witnesses under two descriptions.** Emmerich's seven witnesses and the
  current repertory disagree for six of the seven, in shelfmark, foliation or
  date. The [conspectus siglorum](texts/passio-minor/conspectus-siglorum.md) sets
  them side by side and names what settles each.
- The dating of the *Passio minor*: c. 752, c. 788, c. 840, or the repertory's
  750–850 — and the lead that the text may be **modelled on Arbeo's *Vita
  Corbiniani***, which would constrain it better than the royal title does.
- **Georg Christoph Kilian's family chronicle** in the Staats- und Stadtbibliothek
  Augsburg, which has no known shelfmark and has never been read for this project.
  The family wrote its own archive once already.

**Closed in October 2026:** Levison's page range (both figures were right);
Emmerich's page range (confirmed); the earliest witness (Vienna ÖNB 552);
"St Clegwallabog Killian" (fiction). Hans Kilian was reinstated as a published candidate on 11 December 2026; see [Augsburg pedigree](family/maternal-killion-line.md#augsburg-pedigree-reopened--11-december-2026).

**Closed in December 2026:** the closing chapter of the *Passio minor*. The
archive's reading text had carried a different sentence in place of the genuine
c. 15, without Boniface, "first bishop" or the royal title that carries the
dating evidence. Levison's p. 728 was read on the page image, and on 21 December
2026 the reading text was rebased on his text; see
[texts/passio-minor/apparatus.md](texts/passio-minor/apparatus.md) n. 8 and
[emmerich-chapter-15.md](texts/passio-minor/collation/emmerich-chapter-15.md).

**Settled in November 2026 under the family's FamilySearch genealogy:** the
paternal line (Edgar Kouns → Donald Ray Kouns, 1932–2003), George W. Kouns
(1863–1952), Martha Lanham, Edna Elizabeth Hill and the Atlantic hinge. The
earlier readings are kept as superseded notes in
[family/discrepancies.md](family/discrepancies.md).

Queues: [texts/passio-minor/verification-queue.md](texts/passio-minor/verification-queue.md),
[texts/passio-maior/verification-queue.md](texts/passio-maior/verification-queue.md),
[family/open-questions.md](family/open-questions.md), and
[scholarship/web-survey-2026-10.md](scholarship/web-survey-2026-10.md).

## Conventions

⟨angle brackets⟩ enclose editorial supplements. […] marks a lacuna. Italics in
the English mark words with no Latin equivalent. Numbered notes in the
translations refer to [the apparatus](texts/passio-minor/apparatus.md).

Citations take the form `[@key, locator]`, with the keys in
[`scholarship/references.bib`](scholarship/references.bib).

Three confidence labels are used throughout the family material, and they mean
the same thing everywhere:

- **documented** — anchored in a primary record or an authoritative museum,
  library or biographical reference
- **likely** — consistent derivative reconstruction, underlying record not yet
  inspected
- **speculative** — uncorroborated, or in tension with stronger evidence

## How to cite

Cite this edition for its editorial apparatus, its recension history and its
analyses. The Latin of the *Passio minor* is Levison's (1910); the critical
edition of the *maior* begins here with its closing chapter.

> Kouns, Nicholas Shane. *Kiliani: the critical edition of the Passiones of St
> Kilian and the Würzburg cult, with the Killion–Kouns family archive as a
> companion volume.* Version 1.0.0. 2026.
> https://github.com/nicholaskouns-create/Kiliani
> ORCID: [0009-0008-9292-8450](https://orcid.org/0009-0008-9292-8450)

By the same author, in mathematics: *Moment selection in tensor powers of SU(2)
representations: Fibonacci–Lucas carriers and a Pell ladder*, preprint, 2026.
DOI: [10.5281/zenodo.25579297](https://doi.org/10.5281/zenodo.25579297)

Machine-readable metadata: [`CITATION.cff`](CITATION.cff). The companion volume
has its own citation in [`family/CITATION.cff`](family/CITATION.cff).

## Beside the dossier

**Proposed 2027 Vatican research residency.**
[*From Mission to Manuscript* — full research and application dossier](docs/vatican-study/README.md) ·
[Reviewer overview](docs/vatican-study/index.html). Applicant-prepared plan for
RIGG visiting researcher consideration, including the Campo Santo Kilian
Brotherhood register, primary witnesses, methods, budget and draft
correspondence. No award or institutional endorsement implied.

**Supplied lineage and artistic-output sources (22 November 2026).** Three
documents indexed with SHA-256 digests, claim-level differences and fifteen
artwork identification leads, without superseding the standing family evidence
boundaries: [the source register](family/sources/three-uploaded-lineage-sources-2026-11-22.md).

**Dahn–Alsace paternal reconstruction (11 December 2026).** [Fourteen named generations, 1530–1965](docs/family.html#dahn-alsace) · [source ledger and reproducible genetic comparisons](family/paternal-kouns-line.md#dahnalsace-paternal-reconstruction--11-december-2026). The alternative European pathway is preserved alongside the earlier Germanna line, within the family companion volume.

## Feast

8 July. Kilian, Colonatus, Totnan. Patron of the Diocese of Würzburg.

*Ad maiorem Dei gloriam et ad memoriam Sancti Kiliani, Apostoli Franconiae.*

[The E₄₇ spectral kernel · formalism and verification](docs/e47-spectral-kernel/README.md)

<!-- FUN-WITH-EINSTEIN-2026 -->
### 🪐 Fun With Einstein — mathematical research lab
[Live interactive lab](https://nicholaskouns-create.github.io/fun-with-einstein/) · [Python, Lean, Coq certificate sources](https://github.com/nicholaskouns-create/E47-Kartekeya/tree/main/docs/fun-with-einstein) · [Continuous integration](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/fun-with-einstein.yml)

Exact C₅ ratio φ⁻², E₄₇ rank-47 projector, 250D ancilla measurement and separately scoped stationary Einstein recovery.
<!-- /FUN-WITH-EINSTEIN-2026 -->


---

### E₄₇ · Computed spectral geometry

[Open the interactive E₄₇ visualizer](./e47-geometry/index.html) · [GitHub Pages instrument](https://nicholaskouns-create.github.io/Kiliani/e47-geometry/)

Additive, mobile-friendly 125-site 3D projector-density lattice, five exact rational density slices, seven SU(2) spectral sectors, minimax contraction and five-stage polynomial projection. The 3D embedding is a coordinate visualization of the invariant spectral subspace, not a physical solid.


<!-- ΩBA-PROOF-LINK-20261124 -->
### ΩBA · First-Principles Triadic Contraction and E₄₇ Continuity

[**Open the light-mode interactive ΩBA proof plate**](https://nicholaskouns-create.github.io/omega-ba/) · [Local Unicode derivation](omega-ba/README.md) · [Executable NumPy validation](omega-ba/omega_ba_validation.py) · [Local interactive page](omega-ba/index.html).

A mathematical three-stage alignment → binding → commitment map (𝒪=A∘B∘Ω), Banach strict-contraction proof with explicit assumptions, and a distinct E₄₇ spectral complement contraction (125→47, rate 15/17). Python tests and evidence boundaries are supplied; acoustic, biological and retrocausal effects are not asserted.
<!-- /ΩBA-PROOF-LINK-20261124 -->

<!-- E47-RELATED-REPOS:BEGIN -->
## Related E47 repositories

**Hub:** [E47-Kartekeya](https://github.com/nicholaskouns-create/E47-Kartekeya) holds the canonical E47 kernel, certificates and tests; start there for authority on definitions. Its [Repository constellation](https://github.com/nicholaskouns-create/E47-Kartekeya#repository-constellation) table is the master index of this family.

- [E47-Kartekeya](https://github.com/nicholaskouns-create/E47-Kartekeya) — Hub: finite E47 kernel, certificates, tests, City runtime, Q5 packing ledger
- [Identity](https://github.com/nicholaskouns-create/Identity) — Research laboratory: Lean 4 / Coq proof certificates, LERI, Mnemosyne
- [nicholaskouns-create.github.io](https://github.com/nicholaskouns-create/nicholaskouns-create.github.io) — Root GitHub Pages site, README router and cross-repository vestibule
- [tower](https://github.com/nicholaskouns-create/tower) — Fibonacci–Lucas tower research environment (in-browser runner and receipts)
- [Time](https://github.com/nicholaskouns-create/Time) — E47 Quantum Clock: phase readout, protected clock memory, networked dynamics
- [Radar](https://github.com/nicholaskouns-create/Radar) — Grid × Radar multimodal live observatory and optical–radar atlas
- [E47-Electroweak-Identities](https://github.com/nicholaskouns-create/E47-Electroweak-Identities) — Frozen E47 electroweak identities and mass-ladder recovery
- [E47-Foundry-Lifetime-Intersection](https://github.com/nicholaskouns-create/E47-Foundry-Lifetime-Intersection) — Foundry Data Lifetime algebra run through the locked E47 kernel
- [auth-kernel](https://github.com/nicholaskouns-create/auth-kernel) — Authorization separation kernel (White Hats)
- [bi-a7-semimetal-proofs](https://github.com/nicholaskouns-create/bi-a7-semimetal-proofs) — Bismuth A7 cell certificates and semimetal edge proof (Python-validated)
- [Genesis](https://github.com/nicholaskouns-create/Genesis) — Open EEG intent-decoder benchmark

Root site: [nicholaskouns-create.github.io](https://nicholaskouns-create.github.io/).

Catalogues: [Public App Index](https://gem-sunny-beacon-mountain.grok.me/) · [Instruments](https://nicholaskouns-create.github.io/instruments/) · [E47 Identity bulletin](https://nicholaskouns-create.github.io/e47-identity/).
<!-- E47-RELATED-REPOS:END -->


<!-- E47-QEC-LINK-20261129 -->
### E₄₇ quantum error correction · linked research

[Canonical QEC proof and Python validator](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/e47-qec/) · [Repository evidence](https://github.com/nicholaskouns-create/E47-Kartekeya/tree/main/research/e47-qec) · [Identity mirror](https://nicholaskouns-create.github.io/Identity/research/e47-qec/). Exact 47-dimensional spectral sector, an explicitly correctable isometric error family, and deterministic CPTP recovery for that specified channel. Numerical simulation, not hardware evidence; this reference is additive and independent.
<!-- /E47-QEC-LINK-20261129 -->


## Family archive update · 12 December 2026

[The connected Klein–Kilian–Killion–Kouns genealogy](family/sources/genealogy-audit-2026-12-10.md#familysearch-connected-pedigree--12-december-2026) presents fifteen recorded generations from 1429 to 1965, transcribed from the compiler's FamilySearch screenshots. [Four centuries of cartography](https://nicholaskouns-create.github.io/Kiliani/family.html#kilianplan-400) compares Wolfgang Kilian's 1626 Augsburg map with Nicholas's Mathematical City in 2026. The companion source register preserves the original historical research, collateral lines, and outstanding archival acquisition references.


## The Anna Rose Killion Kouns Family Archive

*Begun by Anna Rose. Continued by her children, Nicholas and Melanie. Preserved for those who come after us.*

[The dedicated family archive](https://nicholaskouns-create.github.io/Kiliani/family.html#anna-rose-archive) honors Anna Rose Killion Kouns (1931–2015) and the family papers she gathered and cherished. [Photograph captions, Reynolds family recollections and source inventory](family/reynolds-hill-branch.md#the-anna-rose-killion-kouns-family-archive).


[Search the family image archive](https://nicholaskouns-create.github.io/Kiliani/genealogy.html) by name, place, page or filename. The [image register](docs/assets/family/image-register.csv) connects 52 original Reynolds–Baker photographs, 12 family plates and web captures, four migration records and seven Augsburg prints to Bibliotheca and Mirador. [Coverage and maintenance](family/README.md#family-image-register).

## Linea Familiae

[Direct Kilian–Killion–Kouns family pedigree transcription](family/maternal-killion-line.md#linea-familiae) · [Illustrated family edition](https://nicholaskouns-create.github.io/Kiliani/family.html#linea-familiae). In memory of Anna Rose Killion Kouns, 1931–2015. The active presentation is the shared 1548–1965 spine (eleven recorded generations). The two incompatible upstream readings and conflicting co-parent readings are retained separately. See [source concordance](family/maternal-killion-line.md#source-concordance).


## Scope of the historical collection

**Scope.** Maintain the medieval Passiones and Würzburg cult, the Augsburg artistic and Roman documentary record, and the narrow Killion–Kouns family companion rooted in Anna Rose's papers. Retain existing collateral research as source material; do not add unrelated pedigrees, mathematical instruments, or new research portals to Kiliani. The saint's devotional name continuity is distinct from lineal descent.

## Dynastic Memory

[Dynastic Memory and Relational Invariance](https://nicholaskouns-create.github.io/Kiliani/dynastic-memory.html) — Carolingian transformation of the Kilian cult, Hedenid charters, royal genealogies, Vatican Reg. lat. 637, and four centuries of cartography. [Research seed](scholarship/dynastic-memory.md) · [Artefact register](docs/assets/dynastic-memory.json) · [Separate interpretive note](interpretive/dynastic-memory.md).


[Sanctification of Succession](https://nicholaskouns-create.github.io/Kiliani/dynastic-memory.html#sanctification-of-succession) · [Digital humanities archive register](https://nicholaskouns-create.github.io/Kiliani/dynastic-memory.html#digital-archives) — Hedenid charter texts, property transfer, comparative hagiography and twenty acquisition resources. Existing source and scan ledgers retained.


## Domus David · 17 December 2026

[Domus David — Bloodline, Anointing and the Transmission of Sacred Kingship](https://nicholaskouns-create.github.io/Kiliani/domus-david.html) · [Research text](scholarship/domus-david.md) · [Source and image ledger](docs/assets/domus-david.json). Abraham, Nimrod, the Babylonian king lists, Cyrus, Judah and Benjamin, the canonical Christ genealogies and the Carolingian reception of Davidic kingship. Independent comparative research; the family pedigree is retained unchanged.
