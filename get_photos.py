"""Download the stock placeholders listed in photos.json into photos/. Skips files that already exist."""
import json, urllib.request
from pathlib import Path
here = Path(__file__).parent
for name, p in json.loads((here / "photos.json").read_text(encoding="utf-8")).items():
    f = here / "photos" / f"{name}.jpg"
    if f.exists() or not p.get("id"):
        continue
    u = f"https://images.pexels.com/photos/{p['id']}/pexels-photo-{p['id']}.jpeg?auto=compress&cs=tinysrgb&w=2000"
    f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "site-builder/1.0"}), timeout=60).read())
    print(name, f.stat().st_size)
