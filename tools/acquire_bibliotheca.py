#!/usr/bin/env python3
"""Download registered public dumps locally, fingerprint, then copy to Drive using rclone."""
import argparse, hashlib, json, pathlib, subprocess, sys
p=argparse.ArgumentParser()
p.add_argument("--remote", required=True, help="Configured rclone remote, e.g. gdrive:")
p.add_argument("--cache", default="bibliotheca-cache")
p.add_argument("--dry-run", action="store_true")
a=p.parse_args()
manifest=json.loads(pathlib.Path(__file__).with_name("bibliotheca-sources.json").read_text())
folders={x["title"]:x["id"] for x in manifest["collections"]}
failures=[]
for s in manifest["sources"]:
    dest=pathlib.Path(a.cache)/s["collection"]/s["file"]
    cmd=["aria2c","--continue=true","--max-tries=5","--retry-wait=10","--auto-file-renaming=false","--dir="+str(dest.parent),"--out="+dest.name,s["url"]]
    remote=a.remote.rstrip(":")+":"
    upload=["rclone","copyto",str(dest),remote+dest.name,"--drive-root-folder-id",folders[s["collection"]],"--checksum"]
    if a.dry_run:
        print(cmd,upload); continue
    try:
        dest.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(cmd,check=True)
        h=hashlib.sha256()
        with dest.open("rb") as f:
            for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
        receipt=dest.with_name(dest.name+".provenance.json")
        receipt.write_text(json.dumps({"source":s["url"],"sha256":h.hexdigest(),"bytes":dest.stat().st_size},indent=2))
        subprocess.run(upload,check=True)
        subprocess.run(["rclone","copyto",str(receipt),remote+receipt.name,"--drive-root-folder-id",folders[s["collection"]],"--checksum"],check=True)
    except (OSError,subprocess.CalledProcessError) as e:
        failures.append(str(e))
print(json.dumps({"failures":failures}))
sys.exit(bool(failures))
