#!/usr/bin/env python3
"""Write docs/data/e47-image/lines.json: the open-licence manuscript lines, grey, one third size, as bytes.
The page and tools/e47_image_benchmark.cjs both read this file, so they work on the same numbers."""
import base64, json, pathlib
from PIL import Image
root = pathlib.Path(__file__).resolve().parents[1] / "docs"
LINES = [
 ("brussels-f137v-detineris", "Brussels, KBR 9290, f. 137v", "CC0", "train"),
 ("brussels-f138r-repercussum", "Brussels, KBR 9290, f. 138r", "CC0", "train"),
 ("brussels-f138v-hora", "Brussels, KBR 9290, f. 138v", "CC0", "train"),
 ("brussels-f138v-martyris", "Brussels, KBR 9290, f. 138v", "CC0", "train"),
 ("brussels-f138v-promise", "Brussels, KBR 9290, f. 138v", "CC0", "test"),
 ("linz-f152r-pollicitus", "Linz, OÖ Landesbibliothek, Hs. 378, f. 152r", "CC BY-SA 3.0 AT", "other"),
 ("windberg-f29r-publicitus", "Munich, BSB, Clm 22242, f. 29r", "Public domain", "other"),
]
out = []
for name, shelf, licence, role in LINES:
    im = Image.open(root / "assets/maior" / f"{name}.jpg").convert("L")
    im = im.resize((round(im.width / 3), round(im.height / 3)), Image.BOX)
    out.append(dict(name=name, shelf=shelf, licence=licence, role=role, w=im.width, h=im.height, b64=base64.b64encode(im.tobytes()).decode()))
p = root / "data/e47-image/lines.json"; p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
