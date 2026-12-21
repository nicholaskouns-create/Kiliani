import argparse,json
from pathlib import Path
from coherence import triangulate
from source_adapters import extract_tei
p=argparse.ArgumentParser()
p.add_argument("input")
p.add_argument("--tei",action="store_true")
p.add_argument("--output",required=True)
a=p.parse_args()
result=extract_tei(a.input) if a.tei else triangulate(json.loads(Path(a.input).read_text()))
Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2))
