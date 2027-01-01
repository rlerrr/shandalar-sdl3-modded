"""Stage the public campaign catalog before packaging or configuring WASM."""

import json
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen
from zipfile import ZipFile


def download(url):
    # The public R2 endpoint rejects the default Python-urllib user agent.
    request = Request(url, headers={"User-Agent": "Shandalar-Campaign-Stager/1.0"})
    with urlopen(request, timeout=120) as response:
        return response.read()


def stage(root, base_url):
    folder = root / "mods"
    folder.mkdir(parents=True, exist_ok=True)
    manifest = download(base_url + "/mods.json")
    entries = json.loads(manifest)["mods"]
    if not entries:
        raise ValueError("Empty campaign catalog")
    for entry in entries:
        name = entry["file"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}\.zip", name):
            raise ValueError(f"Invalid campaign filename: {name}")
        path = folder / name
        data = download(f"{base_url}/{name}")
        if len(data) != entry["bytes"]:
            raise ValueError(f"Unexpected size for {name}")
        path.write_bytes(data)
        with ZipFile(path) as archive:
            if not archive.namelist():
                raise ValueError(f"Empty campaign: {name}")
        print(f"Staged {name}")
    (folder / "mods.json").write_bytes(manifest)


if __name__ == "__main__":
    stage(Path(sys.argv[1]), "https://pub-30fbc79e79144d6ca3a50c9a7e1b3011.r2.dev/mods")
