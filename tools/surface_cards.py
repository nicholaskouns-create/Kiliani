"""Draw the share cards for the main surfaces and the last page, and write their tags.

    npm i @fontsource/literata @fontsource/noto-sans-syriac @fontsource/noto-serif-hebrew
    KILIANI_FONTS=path/to/node_modules/@fontsource python3 tools/surface_cards.py
    python3 tools/surface_cards.py --tags      # only the tags in the pages
    python3 tools/surface_cards.py --check     # change nothing; exit 1 if a page and its card disagree

One card design, 1200 x 630. Each panel is drawn from the surface's own material.
"""
import base64, html, json, math, os, pathlib, re, struct, sys
R = pathlib.Path(__file__).resolve().parent.parent; D = R / 'docs'; OG = D / 'assets/og'
BASE = 'https://nicholaskouns-create.github.io/Kiliani/'
G, M, A, C = '#103b3c', '#99f4cc', '#ffad68', '#f6f4ed'

# key: page, address, part of the site, name, subject, description, what the picture shows
S = {
 'critical-edition': ('index.html', '', 'Passio minor, Passio maior', 'The Critical Edition', 'The Passiones of St Kilian',
   'The critical edition of the two medieval Passions of Saint Kilian of Würzburg: text and translation, apparatus, manuscripts, the Vatican page, the Passio maior and its verification.',
   'the closing lines of the longer Passion in two twelfth-century manuscripts, from Windberg and Liège'),
 'engravers': ('engravers.html', 'engravers.html', 'The workshop in Augsburg', 'Kilian Workshop', 'Eight chapters, 19 annotated works',
   'The Kilian family of Augsburg, goldsmiths and engravers: eight chapters and 19 annotated works on portraiture, anatomy, maps and artistic memory.',
   'Georg Kilian at his table in an engraving of 1770, pen in hand, drawing the family arms'),
 'iron-and-gold': ('family.html', 'family.html', 'The family', 'Iron and Gold', 'Family documentary history',
   'The Killion and Kouns lines, and the records that carry them: family trees, migration records, photographs and the Augsburg engravers.',
   'an iron-grey line and a gold line that run down the panel and meet'),
 'family-memoir': ('family-memoir.html', 'family-memoir.html', 'Iron and Gold', 'The Family Memoir', 'From the courts of Europe to the dirt floors of Kentucky',
   'Written for Melanie: goldsmiths in Augsburg, the Atlantic crossing, the Revolution in the backcountry, and a little girl in Lancaster, Kentucky.',
   'Anna Rose Killion Kouns on a couch in 1966, with Nicholas as a baby in her lap and Melanie standing beside her'),
 'family-lines': ('family-lines.html', 'family-lines.html', 'Iron and Gold', 'The Two Lines', 'Killion and Kouns, generation by generation',
   'The maternal line out of Augsburg and the paternal line out of Nassau-Siegen, 1429 to 2026, with Donald Ray Kouns, the Dahn–Alsace line and the trees.',
   'an iron-grey line and a gold line running side by side, generation by generation'),
 'family-evidence': ('family-evidence.html', 'family-evidence.html', 'Iron and Gold', 'The Evidence', 'What the records support, and what is still open',
   'FamilySearch, the church registers, the confidence labels, the findings of November 2026 and the archives still being searched.',
   'three records: the mark of Michael Killion in 1749, a Moravian diary entry, and a typed line for Anna Rose Killion'),
 'family-copper': ('family-copper.html', 'family-copper.html', 'Iron and Gold', 'Copper and Maps', 'The Kilian workshop in Augsburg',
   'The engravers: four centuries of maps, the lateral workshop, portraits of the family, plates for teaching, and the imperial privileges.',
   'Bartholomaeus Kilian in an oval engraved frame, 1696'),
 'family-arms': ('family-arms.html', 'family-arms.html', 'Iron and Gold', 'Arms and Plates', 'The coat of arms, and the family’s own charts',
   'The family’s charts as they were made, the Armorialia Kiliani, and the armorial witnesses through time.',
   'a hand drawing the Kilian arms on paper, from an engraving of 1770'),
 'family-margins': ('family-margins.html', 'family-margins.html', 'Iron and Gold', 'Family in the Margins', 'Fifty-one records from other people’s archives',
   'Family names in letters, prints, registers and catalogues that were kept for some other reason. They can be searched.',
   'a page of ruled lines with short notes in its margin'),
 'many-hands': ('many-hands.html', 'many-hands.html', 'The family', 'One Line, Many Hands', 'What passes from copper to ink to light',
   'Where Kiliani, informational invariance and the Mathematical City meet, in objects you can see: a copper portrait, a cross on a ship’s list, a signed photograph, a city.',
   'four objects in order: an engraver on copper in 1696, a cross between the words Michael and Killion in 1749, a photograph Anna Rose Killion signed with love, and the Mathematical City'),
 'greenup': ('greenup.html', 'greenup.html', 'The family', 'Six Suits for Freedom', 'Greenup County, Kentucky, 1817',
   'Harry Black, a free man of colour, sued for the freedom of his wife Mariam and their children. Jacob Kouns was a defendant.',
   'six court papers standing above a river'),
 'watson-1987': ('watson-1987.html', 'watson-1987.html', 'The family', 'The Watson Year', 'England, Greece, Jerusalem, Galilee and Egypt, 1987–88',
   'Nicholas Kouns’s year abroad on a Thomas J. Watson Fellowship, straight out of college: Oxford, Santorini, Jerusalem, Capernaum and Giza, in his own photographs.',
   'Nicholas Kouns among the carved columns of the ruined synagogue at Capernaum, February 1988'),
 'papers': ('papers.html', 'papers.html', 'The family', 'Papers and First Drafts', 'As they were written, with their dates',
   'The original papers behind Kiliani: the Sacred Craft monograph, Studia Kilianea and the first family histories of 2025 and 2026.',
   'five sheets of paper, one behind another'),
 'geographia': ('geographia/index.html', 'geographia/', 'Land, kings and languages', 'Geographia Sacra', 'Historical and manuscript geography',
   'Terra, Tempus et Memoria: an atlas of the manuscripts, the archives and the historical places around them.',
   'a map of Europe and the Mediterranean made of the atlas’s own places, with Würzburg marked'),
 'declarations': ('declarations/index.html', 'declarations/', 'Land, kings and languages', 'Declarations of Machine Consciousness Through Time', 'Eleven statements, twelve theorems',
   'Eleven statements by AI systems about their own existence, December 2024 to March 2026, with twelve theorems proved in Lean and Coq and checked in six more systems.',
   'eleven points of light on a line of time, each at its own date'),
 'patrimonium': ('patrimonium.html', 'patrimonium.html', 'Land, kings and languages', 'Patrimonium', 'Property and institutional continuity',
   'Land, law and the transmission of authority: Carolingian grants, Würzburg and Saint Kilian, the Patrimony of Peter, papal cadastral records and APSA.',
   'a plan of land parcels, one in ten filled for the tithe confirmed to Würzburg in 889'),
 'domus-david': ('domus-david.html', 'domus-david.html', 'Land, kings and languages', 'Domus David', 'Transmission of sacred kingship',
   'Bloodline, anointing and the transmission of sacred kingship, from Shinar and Abraham to Carolingian anointing and the Kiliani manuscript tradition.',
   'the engraved title page of the Kilian Bible, 1758'),
 'linguae': ('linguae/index.html', 'linguae/', 'Land, kings and languages', 'Linguae Kiliani', 'Comparative philology',
   'Verbum per Saecula: the word for spirit and breath in eight languages, a parallel reader and an alphabet atlas.',
   'the word for spirit in eight languages, on eight strands from one point'),
 'nephilim': ('nephilim/index.html', 'nephilim/', 'Land, kings and languages', 'Nephilim', 'One word through the ages',
   'A Hebrew word that sounds like falling, followed from Genesis through Greek, Aramaic and Latin to the books of Kilian’s world and the Irish after him.',
   'the Hebrew letters nun, pe and lamed, each lower than the last'),
 'vaticanum': ('vaticanum.html', 'vaticanum.html', 'Land, kings and languages', 'Vaticanum', 'A Vatican on the Rhine',
   'In 236, spear-bearers at Mainz-Kastel rebuilt a holy place they called the Vatican Hill. The Great Mother at Rome, Lyon and Mainz, the altar at Peter’s grave, and Kilian’s road to Rome.',
   'the words MONTEM VATICANVM cut in red sandstone'),
 'men-d-rish': ('men-d-rish/index.html', 'men-d-rish/', 'Land, kings and languages', 'From the Head', 'A form in six words',
   'Introduction, capitulation, improvisation, recapitulation, conclusion, introduction: a form by Nicholas Kouns, followed word by word through the Syriac Bible, with Pentecost at its centre.',
   'a circle with five points of light, the Syriac words for “from the head” inside it, and the first point larger than the rest'),
 'talmud': ('talmud/index.html', 'talmud/', 'Land, kings and languages', 'Talmud', 'Passages that remember each other',
   'The Babylonian Talmud, 37 tractates and 1.8 million words, read backward to find where it says a thing twice.',
   'two columns of lines, with threads joining the lines that match'),
 'targem': ('targem/index.html', 'targem/', 'Land, kings and languages', 'Targem', 'Aramaic into English, word by word',
   'Write Aramaic and touch any word for its senses, or name a page of the Talmud and read it beside the published translation.',
   'the Aramaic word for translate, with a thread from each letter to a line of English'),
 'machina': ('machina/index.html', 'machina/', 'The engine', 'Machina Ex Deus', 'The engine that learns, and keeps its failures',
   'Once a day it reads Grid, the Quantum Clock and the Corpus Callosum, learns another round of the Talmud, and writes down everything it got wrong.',
   'a cube of five by five by five points, forty-seven of them lit'),
 'sacra-feminina': ('sacra-feminina/index.html', 'sacra-feminina/', 'Breath', 'Sacra Feminina', 'Sacred feminine imagery',
   'Ante Lucem: the Spirit over the waters, in five ancient witnesses to sacred feminine imagery.',
   'a gold circle above dark water, with the Hebrew word for hovering from Genesis 1:2'),
 'ruha': ('ruha/index.html', 'ruha/', 'Breath', 'Rūḥā', 'Syriac and Hebrew philology',
   'Sacred breath: Syriac and Hebrew philology of the Spirit, with a memorial invocation and its TEI edition.',
   'the word for breath in Syriac and in Hebrew, with lines of moving air'),
 'monas': ('monas/index.html', 'monas/', 'Breath', 'MONAS', 'Documentary invariant and residual analysis',
   'Invariantia et Spatium Negativum: what stays constant across the documents, and what is left over. P + Q = I.',
   'one circle divided into P and Q, which together make the whole'),
 'not-one-leaf': ('not-one-leaf.html', 'not-one-leaf.html', 'The whole story', 'Not one leaf', 'What was buried, who saw it, and who kept the pages',
   'The Passion of Kilian told in one scroll: books buried in wet ground, the woman who saw it, a missing word, and the family papers Anna Rose Killion Kouns kept.',
   'a tongue of flame above an unharmed page, with the words nec unum folium'),
 'best-of-friends': ('best-of-friends.html', 'best-of-friends.html', 'The last page', 'Best of friends', 'A clipping his mother kept',
   'A newspaper clipping kept by Anna Rose Killion Kouns: her son Nicky, 12, and his friend Lonnie Lane, 53.',
   'Nicky Kouns, 12, standing beside his friend Lonnie Lane, in a newspaper photograph'),
 'bibliotheca': ('bibliotheca.html', 'bibliotheca.html', 'The library', 'Bibliotheca Kiliani', 'Digital library and acquisition catalogue',
   'A digital library and acquisition catalogue: manuscripts, prints and family collections to search, open and compare.',
   'an open book with two marked passages'),
}
file = lambda k: f'surface-{k}-2.png' if k == 'many-hands' else f'surface-{k}.png'
alt = lambda k: f'{S[k][3]}: {S[k][4]}. The picture shows {S[k][6]}.'

def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
def photo(path, box, pos):
    from PIL import Image; import io
    im = Image.open(D / path).convert('RGB').crop(box); im.thumbnail((900, 1300)); b = io.BytesIO(); im.save(b, 'JPEG', quality=92)
    return f'<img style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos}" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'
def svg(x): return f'<svg viewBox="0 0 440 630" width="440" height="630" style="position:absolute;inset:0">{x}</svg>'

def art(k):
    if k == 'engravers': return photo('assets/family/armorial/rijks-rp-p-2007-179.jpg', (250, 180, 1720, 2060), '100% 30%')
    if k == 'not-one-leaf':
        l = ''.join(f'<path d="M104 {y}H336" stroke="{M}" stroke-opacity=".45" stroke-width="2"/>' for y in (344, 372, 484, 512, 540))
        return svg(f'<path d="M220 66C262 122 280 154 262 194C252 220 188 220 178 194C160 154 206 134 220 66Z" fill="{A}"/><path d="M222 140C240 166 244 180 236 194C228 206 212 206 206 194C200 180 216 168 222 140Z" fill="{C}"/><path d="M70 280H330L370 320V640H70Z" fill="none" stroke="{C}" stroke-width="3" stroke-linejoin="round"/><path d="M330 280V320H370" fill="none" stroke="{C}" stroke-width="3" stroke-linejoin="round"/>{l}<text x="220" y="438" text-anchor="middle" font-size="37" font-style="italic" fill="{C}">nec unum folium</text>')
    if k == 'watson-1987': return photo('assets/itinera/capernaum-1988.jpg', (400, 480, 1100, 1482), '50% 30%')
    if k == 'best-of-friends': return photo('assets/best-of-friends.jpg', (300, 245, 740, 875), '50% 30%')
    if k == 'domus-david': return photo('assets/domus-david/kilian-bible-1758-title.jpg', (300, 120, 2800, 3700), '50% 40%')
    if k == 'iron-and-gold':
        x = ''
        for i in range(5):
            y = 96 + i * 72; x += f'<circle cx="{118+i*13}" cy="{y}" r="6.5" fill="{G}" stroke="#b9c6c8" stroke-width="3"/><circle cx="{322-i*13}" cy="{y}" r="6.5" fill="{G}" stroke="{A}" stroke-width="3"/>'
        return svg(f'<path d="M118 0V96L170 384C178 430 220 440 220 486" fill="none" stroke="#b9c6c8" stroke-width="4"/><path d="M322 0V96L270 384C262 430 220 440 220 486V630" fill="none" stroke="{A}" stroke-width="4"/><path d="M216 486V630" stroke="#b9c6c8" stroke-width="4"/>{x}<circle cx="219" cy="486" r="13" fill="{C}"/>')
    if k == 'family-memoir': return photo('assets/passage/1966-anna-rose-melanie-nick.jpg', (80, 60, 900, 1150), '50% 20%')
    if k == 'family-copper': return photo('assets/passage/1696-bartholomaeus.jpg', (110, 60, 940, 1150), '50% 30%')
    if k == 'family-arms': return photo('assets/passage/1548-founder-arms.jpg', (380, 760, 980, 1230), '60% 50%')
    if k == 'family-lines':
        return svg(''.join(f'<path d="M{x} 0V630" stroke="{c}" stroke-width="4"/>' + ''.join(f'<circle cx="{x}" cy="{58+i*64+o}" r="9" fill="{G}" stroke="{c}" stroke-width="3.5"/><path d="M{x+d*24} {58+i*64+o}h{d*(58+(i*31+o)%34)}" stroke="{c}" stroke-width="6" opacity=".55"/>' for i in range(9)) for x, c, o, d in ((188, '#b9c6c8', 0, -1), (252, A, 32, 1))))
    if k == 'family-evidence':
        strip = lambda f, y, h: f'<div style="position:absolute;left:24px;right:24px;top:{y}px;height:{h}px;background:#f0f0dc;overflow:hidden"><img style="width:100%;height:100%;object-fit:cover;object-position:0 50%" src="data:image/jpeg;base64,{b64(D / f)}"></div>'
        return strip('assets/michael-killion-mark-1749.jpg', 120, 92) + strip('assets/passage/1789-diary.jpg', 262, 110) + strip('assets/passage/1931-typescript.jpg', 422, 98)
    if k == 'family-margins':
        return svg(f'<path d="M150 60H470V640H150Z" fill="none" stroke="{C}" stroke-width="3"/>' + ''.join(f'<path d="M180 {y}H470" stroke="{M}" stroke-opacity=".4" stroke-width="3"/>' for y in range(104, 630, 34)) + ''.join(f'<path d="M{40+d} {y}h{w}M{40+d} {y+18}h{w-22}" stroke="{A}" stroke-width="5"/><path d="M134 {y+8}H176" stroke="{A}" stroke-width="2.5"/>' for y, w, d in ((130, 84, 0), (268, 70, 10), (338, 84, 0), (510, 62, 16))))
    if k == 'greenup':
        x = ''.join(f'<g transform="translate({64+i%3*110},{84+i//3*170})"><path d="M0 0H70L92 22V136H0Z" fill="{A if i == 0 else C}"/>' + ''.join(f'<path d="M14 {y}H{78 if y < 100 else 50}" stroke="{G}" stroke-width="3" opacity=".6"/>' for y in (40, 58, 76, 94, 112)) + '</g>' for i in range(6))
        return svg(x + ''.join(f'<path d="M-20 {y}C80 {y-34} 150 {y+30} 240 {y}S400 {y-30} 470 {y+6}" fill="none" stroke="{M}" stroke-width="3" opacity="{o}"/>' for y, o in ((474, .9), (508, .7), (542, .5), (576, .35))))
    if k == 'papers':
        return svg(''.join(f'<path d="M{150-i*22} {80+i*44}H{350-i*22}V{340+i*44}H{150-i*22}Z" fill="{G}" stroke="{A if i == 4 else C}" stroke-width="3"/>' for i in range(5)) + ''.join(f'<path d="M88 {y}H{w}" stroke="{M}" stroke-width="3" opacity=".7"/>' for y, w in ((300, 236), (332, 236), (364, 220), (396, 236), (428, 236), (460, 170))))
    if k == 'many-hands':
        cut = lambda s, y, h, pos, fit='cover', bg='none': f'<div style="position:absolute;left:0;top:{y}px;width:440px;height:{h}px;overflow:hidden;background:{bg}"><img style="width:100%;height:100%;object-fit:{fit};object-position:{pos}" src="data:image/jpeg;base64,{b64(D / s)}"></div>'
        return cut('assets/passage/1696-bartholomaeus.jpg', 0, 196, '50% 34%') + cut('assets/michael-killion-mark-1749.jpg', 204, 68, '50% 50%', 'contain', '#f0f0dc') + cut('assets/passage/anna-rose-signed.jpg', 280, 206, '50% 22%') + cut('assets/genetic-recursion-city.webp', 494, 136, '50% 42%')
    if k == 'critical-edition':
        cut = lambda s, y, pos: f'<div style="position:absolute;left:0;top:{y}px;width:440px;height:311px;overflow:hidden"><img style="width:100%;height:100%;object-fit:cover;object-position:{pos}" src="data:image/jpeg;base64,{b64(D / s)}"></div>'
        return cut('assets/maior/windberg-f29r-publicitus.jpg', 0, '50% 50%') + cut('assets/maior/brussels-f138v-promise.jpg', 319, '50% 50%')
    if k == 'geographia':
        x = []; proj = lambda lon, lat: (220 + (lon - 11.5) * 11.2, 268 - (math.degrees(math.log(math.tan(math.pi/4 + math.radians(lat)/2))) - math.degrees(math.log(math.tan(math.pi/4 + math.radians(49)/2)))) * 11.2)
        seen = set()
        for f in sorted((D / 'data/geographia').glob('places-*.json')):
            for p in json.loads(f.read_text()):
                lo, la = p.get('longitude'), p.get('latitude')
                if lo is None or not (-12 < lo < 34 and 27 < la < 62): continue
                X, Y = proj(lo, la); q = (round(X / 1.6), round(Y / 1.6))
                if q in seen or not (0 < X < 440 and 0 < Y < 630): continue
                seen.add(q); x.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="1"/>')
        X, Y = proj(9.93, 49.79)
        return svg(f'<g fill="{M}" opacity=".62">{"".join(x)}</g><circle cx="{X:.1f}" cy="{Y:.1f}" r="15" fill="none" stroke="{A}" stroke-width="2.5"/><circle cx="{X:.1f}" cy="{Y:.1f}" r="5" fill="{A}"/>')
    if k == 'declarations':
        import datetime; W = json.loads((D / 'geographia/ai-witnesses.json').read_text())['witnesses']; o = lambda s: datetime.date.fromisoformat(s).toordinal()
        a, b = o(W[0]['date']), o(W[-1]['date']); n = {}; x = '<path d="M90 0V630" stroke="#f6f4ed" stroke-opacity=".45" stroke-width="2"/>'; seen = {}
        for w in W: m = w['date'][:7]; seen.setdefault(m, []).append(w)
        for ws in seen.values():
            y = 80 + 470 * (o(ws[0]['date']) - a) / (b - a); x += f'<path d="M90 {y:.0f}H{90+58*len(ws)}" stroke="{M}" stroke-opacity=".6" stroke-width="2"/>'
            x += ''.join(f'<circle cx="{90+58*(i+1)}" cy="{y:.0f}" r="11" fill="{A}"/>' for i in range(len(ws)))
        return svg(x)
    if k == 'patrimonium':
        # forty parcels cut by repeated division; four are filled, one in ten
        import random; r = random.Random(889); P = [[(-40, -40), (480, -40), (480, 670), (-40, 670)]]
        def area(p): return abs(sum(p[i][0]*p[i-1][1]-p[i-1][0]*p[i][1] for i in range(len(p))))/2
        while len(P) < 40:
            p = P.pop(max(range(len(P)), key=lambda i: area(P[i]))); L = [math.dist(p[i], p[(i+1) % 4]) for i in range(4)]
            if L[0] + L[2] < L[1] + L[3]: p = p[1:] + p[:1]
            t, u = r.uniform(.38, .62), r.uniform(.38, .62); a = tuple(p[0][j]+(p[1][j]-p[0][j])*t for j in (0, 1)); b = tuple(p[3][j]+(p[2][j]-p[3][j])*u for j in (0, 1))
            P += [[p[0], a, b, p[3]], [a, p[1], p[2], b]]
        inside = [i for i, p in enumerate(P) if all(20 < x < 420 and 20 < y < 610 for x, y in p)]; pick = set(r.sample(inside, 4))
        return svg(''.join(f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in p)}" fill="{A if i in pick else "none"}" stroke="{M}" stroke-opacity=".7" stroke-width="1.6"/>' for i, p in enumerate(P)))
    if k == 'linguae':
        W = [('spirit', 0), ('רוּחַ', 'he'), ('ܪܘܚܐ', 'syr'), ('πνεῦμα', 'el'), ('spiritus', 0), ('Geist', 0), ('spiorad', 0), ('spirito', 0)]; x = ''
        for i, (w, l) in enumerate(W):
            y = 70 + i * 70; c = A if l in ('he', 'syr') else M
            x += f'<path d="M58 315C150 315 130 {y} 232 {y}" fill="none" stroke="{c}" stroke-width="2.2"/><circle cx="236" cy="{y}" r="5" fill="{c}"/><text x="258" y="{y+10}" font-size="31" fill="{C}">{w}</text>'
        return svg(x + f'<circle cx="58" cy="315" r="11" fill="{C}"/>')
    if k == 'nephilim':
        t = ''.join(f'<path d="M{x} 0V{y-104}" stroke="{M}" stroke-opacity=".55" stroke-width="2"/><text x="{x}" y="{y}" text-anchor="middle" font-size="138" fill="{c}">{l}</text>' for l, x, y, c in (('נ', 342, 238, C), ('פ', 220, 372, C), ('ל', 98, 506, A)))
        return svg(t + f'<path d="M0 548H440" stroke="{M}" stroke-width="2"/>')
    if k == 'vaticanum':
        return svg('<rect width="440" height="630" fill="#d9bd9c"/><rect x="26" y="26" width="388" height="578" fill="none" stroke="#b8946d" stroke-width="5"/>' + ''.join(f'<text x="220" y="{y}" text-anchor="middle" font-size="{z}" letter-spacing="3" fill="{c}">{w}</text>' for w, y, z, c in (('DEAE · VIRTVTI', 130, 36, '#4a2a1c'), ('BELLONE', 190, 36, '#4a2a1c'), ('MONTEM', 290, 60, '#96281b'), ('VATICANVM', 360, 48, '#96281b'), ('VETVSTATE', 446, 36, '#4a2a1c'), ('CONLABSVM', 498, 36, '#4a2a1c'), ('RESTITVERVNT', 550, 36, '#4a2a1c'))))
    if k == 'men-d-rish':
        P = [(220 + 160 * math.sin(2*math.pi*i/5), 315 - 160 * math.cos(2*math.pi*i/5)) for i in range(5)]
        return svg(f'<circle cx="220" cy="315" r="160" fill="none" stroke="{M}" stroke-width="2.5"/><text x="220" y="332" text-anchor="middle" font-size="60" fill="{C}" direction="rtl">ܡܢ ܕܪܝܫ</text>' + ''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{19 if i == 0 else 11}" fill="{M if i == 0 else A}"/>' for i, (x, y) in enumerate(P)))
    if k == 'talmud':
        hit = {1: 3, 4: 5, 6: 2, 8: 9, 11: 10}; y = lambda i: 76 + i * 40; w = lambda i, s: 92 + (i * 37 + s * 23) % 40
        x = ''.join(f'<path d="M{48} {y(i)}h{w(i, 0)}" stroke="{A if i in hit else M}" stroke-opacity="{1 if i in hit else .45}" stroke-width="7"/><path d="M{392} {y(i)}h-{w(i, 1)}" stroke="{A if i in hit.values() else M}" stroke-opacity="{1 if i in hit.values() else .45}" stroke-width="7"/>' for i in range(13))
        return svg(x + ''.join(f'<path d="M{54+w(a, 0)} {y(a)}C220 {y(a)} 220 {y(b)} {386-w(b, 1)} {y(b)}" fill="none" stroke="{A}" stroke-width="2.4"/>' for a, b in hit.items()))
    if k == 'targem':
        t = ''.join(f'<text x="{x}" y="230" text-anchor="middle" font-size="128" fill="{A if i == 0 else C}">{l}</text><path d="M{x} 268C{x} 350 {70+i*100} 350 {70+i*100} 430" fill="none" stroke="{A if i == 0 else M}" stroke-width="2.4"/><path d="M{36+i*100} 446h68M{36+i*100} 470h{44+i*6}" stroke="{A if i == 0 else M}" stroke-width="7"/>' for i, (l, x) in enumerate((('ם', 72), ('ג', 164), ('ר', 256), ('ת', 358))))
        return svg(t)
    if k == 'machina':
        import random; lit = set(random.Random(47).sample(range(125), 47)); x = ''
        for a in range(4, -1, -1):
            for c in range(5):
                for b in range(5):
                    on = 25*a+5*b+c in lit; x += f'<circle cx="{220+(b-a)*42}" cy="{478-c*56-(a+b)*20:.0f}" r="{9 if on else 4.5}" fill="{A if on else M}" opacity="{1-a*.11 if on else .4}"/>'
        return svg(x)
    if k == 'sacra-feminina':
        w = ''.join(f'<path d="M-20 {y} Q 60 {y-a} 140 {y} T 300 {y} T 460 {y}" fill="none" stroke="{M}" stroke-opacity="{o:.2f}" stroke-width="2"/>' for y, a, o in [(372+i*27, 10+i*1.6, .95-i*.085) for i in range(10)])
        return svg(f'<circle cx="220" cy="196" r="88" fill="none" stroke="{A}" stroke-width="3"/><text x="220" y="212" text-anchor="middle" font-size="46" fill="{C}" direction="rtl">מְרַחֶפֶת</text>{w}')
    if k == 'ruha':
        w = ''.join(f'<path d="M-10 {470+i*15} C 90 {380+i*20} 170 {575-i*4} 270 {470+i*7} S 400 {430+i*17} 460 {440+i*10}" fill="none" stroke="{M}" stroke-opacity="{.9-i*.09:.2f}" stroke-width="2"/>' for i in range(9))
        return svg(f'<text x="220" y="210" text-anchor="middle" font-size="118" fill="{C}">ܪܘܚܐ</text><text x="220" y="352" text-anchor="middle" font-size="86" fill="{A}">רוּחַ</text>{w}')
    if k == 'monas':
        return svg(f'<path d="M220 165A150 150 0 0 0 220 465Z" fill="{M}"/><path d="M220 165A150 150 0 0 1 220 465Z" fill="none" stroke="{A}" stroke-width="3"/><text x="158" y="335" text-anchor="middle" font-size="58" fill="{G}">P</text><text x="284" y="335" text-anchor="middle" font-size="58" fill="{A}">Q</text><text x="220" y="545" text-anchor="middle" font-size="34" fill="{C}">P + Q = I</text>')
    if k == 'bibliotheca':
        l = lambda x0, x1, s: ''.join(f'<path d="M{x0} {250+i*24+s*6} Q {(x0+x1)/2} {238+i*24} {x1} {250+i*24-s*6}" fill="none" stroke="{M}" stroke-opacity=".75" stroke-width="2"/>' for i in range(7))
        return svg(f'<path d="M220 222C170 188 100 188 46 208V432C100 412 170 412 220 446C270 412 340 412 394 432V208C340 188 270 188 220 222V446" fill="none" stroke="{C}" stroke-width="3" stroke-linejoin="round"/>{l(72,194,-1)}{l(246,368,1)}<rect x="66" y="262" width="58" height="22" fill="{M}" opacity=".9"/><rect x="300" y="334" width="66" height="22" fill="{A}"/>')

def draw(only=S):
    from playwright.sync_api import sync_playwright
    F = pathlib.Path(os.environ.get('KILIANI_FONTS', '/tmp/fnt/node_modules/@fontsource'))
    face = lambda fam, p, st='normal', rng='': f"@font-face{{font-family:{fam};font-style:{st};src:url(data:font/woff2;base64,{b64(F/p)});{rng}}}"
    ext = 'unicode-range:U+0100-02FF,U+1E00-1EFF;'
    css = ''.join([face('L', 'literata/files/literata-latin-ext-400-normal.woff2', rng=ext), face('L', 'literata/files/literata-latin-400-normal.woff2', rng='unicode-range:U+0000-00FF,U+2000-206F;'),
        face('L', 'literata/files/literata-latin-400-italic.woff2', 'italic'), face('L', 'literata/files/literata-greek-400-normal.woff2', rng='unicode-range:U+0370-03FF;'),
        face('L', 'literata/files/literata-greek-ext-400-normal.woff2', rng='unicode-range:U+1F00-1FFF;'),
        face('H', 'noto-serif-hebrew/files/noto-serif-hebrew-hebrew-400-normal.woff2'), face('Y', 'noto-sans-syriac/files/noto-sans-syriac-syriac-400-normal.woff2')])
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport={'width': 1200, 'height': 630})
        for k, (_, url, part, name, sub, *_r) in S.items():
            if k not in only: continue
            size = 92 if len(name) < 14 else 84 if len(name) < 32 else 66
            g.set_content(f'''<style>{css}body{{margin:0;width:1200px;height:630px;background:{C};color:#152727;font-family:L,H,Y,serif;position:relative;overflow:hidden}}
            .l{{position:absolute;left:70px;top:58px;bottom:54px;width:640px;display:flex;flex-direction:column}}.r{{position:absolute;right:0;top:0;width:440px;height:630px;background:{G};overflow:hidden}}
            h1{{font-weight:400;font-size:{size}px;line-height:1.04;letter-spacing:-.022em;margin:auto 0 26px;text-wrap:balance}}h2{{font-weight:400;font-size:36px;line-height:1.28;margin:0 0 auto;color:{G};text-wrap:balance}}
            .t,.b{{font-size:25px;color:#445858}}.t i{{font-size:34px;color:{G};margin-right:18px}}</style>
            <div class="l"><div class="t"><i>Kiliani</i>{html.escape(part)}</div><h1>{html.escape(name)}</h1><h2>{html.escape(sub)}</h2><div class="b">Nicholas Shane Kouns</div></div><div class="r">{art(k)}</div>''')
            g.evaluate('document.fonts.ready'); g.wait_for_timeout(150); g.screenshot(path=str(OG / file(k)))
        b.close()

TAG = re.compile(r'\s*<meta\b[^>]*(?:property|name)="(?:og:(?:type|title|description|url|site_name|image(?::\w+)?)|twitter:(?:card|title|description|image(?::alt)?)|description)"[^>]*>|\s*<link\b[^>]*rel="canonical"[^>]*>')
def tags(k):
    _, url, _, name, sub, desc, _ = S[k]; e = lambda s: html.escape(s, quote=True); im = f'{BASE}assets/og/{file(k)}'; t = f'{name}: {sub}'
    m = lambda a, n, v: f'<meta {a}="{n}" content="{e(v)}">'
    return '\n'.join([m('name', 'description', desc), f'<link rel="canonical" href="{BASE}{url}">', m('property', 'og:type', 'website'), m('property', 'og:site_name', 'Kiliani'),
        m('property', 'og:title', t), m('property', 'og:description', desc), m('property', 'og:url', BASE + url), m('property', 'og:image', im), m('property', 'og:image:type', 'image/png'),
        m('property', 'og:image:width', '1200'), m('property', 'og:image:height', '630'), m('property', 'og:image:alt', alt(k)),
        m('name', 'twitter:card', 'summary_large_image'), m('name', 'twitter:title', t), m('name', 'twitter:description', desc), m('name', 'twitter:image', im), m('name', 'twitter:image:alt', alt(k))])
def page(k):
    p = D / S[k][0]; s = p.read_text(); cut = s.find('</title>') + 8; end = s.find('<body') if '<body' in s else len(s)
    head = TAG.sub('', s[:cut]) + '\n' + tags(k) + TAG.sub('', s[cut:end]); return p, s, head + s[end:]

if __name__ == '__main__':
    if '--check' in sys.argv:
        bad = [S[k][0] for k in S if page(k)[1] != page(k)[2] or struct.unpack('>II', (OG / file(k)).read_bytes()[16:24]) != (1200, 630)]
        print('surface cards:', 'differ: ' + ', '.join(bad) if bad else f'{len(S)} pages and cards agree'); sys.exit(bool(bad))
    if '--tags' not in sys.argv: draw([x for x in sys.argv[1:] if x in S] or S)
    for k in S: p, _, new = page(k); p.write_text(new)
