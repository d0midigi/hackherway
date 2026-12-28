#!/usr/bin/env python3
"""Fetch and verify the site's self-hosted OFL fonts during repository automation."""

from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "assets" / "fonts"
BASE = "https://fonts.gstatic.com/s"
FILES = {
    "ibm-plex-mono-400.ttf": (f"{BASE}/ibmplexmono/v23/-F63fjptAgt5VM-kVkqdyU8n5ig.ttf", "5cbc4288c3489acb668caf9bb59fcab8767f961575ad74c1366c40bc43a8cde3"),
    "ibm-plex-mono-500.ttf": (f"{BASE}/ibmplexmono/v23/-F6qfjptAgt5VM-kVkqdyU8n3twJ8lc.ttf", "249a8ba4a836742e86a7465dcfa30ea433a8c50b5d1ec7eaeecab28403409760"),
    "ibm-plex-mono-600.ttf": (f"{BASE}/ibmplexmono/v23/-F6qfjptAgt5VM-kVkqdyU8n3vAO8lc.ttf", "600ee36d62d930b6186ed561d233090aa5f0a3dc626e87973f9f2d72e7f68bd3"),
    "space-grotesk-400.ttf": (f"{BASE}/spacegrotesk/v22/V8mQoQDjQSkFtoMM3T6r8E7mF71Q-gOoraIAEj7oUUsj.ttf", "ec926d5065eaca49a48f96e312bbae0bbc5733c24215cf5dfabbdccee926fef7"),
    "space-grotesk-500.ttf": (f"{BASE}/spacegrotesk/v22/V8mQoQDjQSkFtoMM3T6r8E7mF71Q-gOoraIAEj7aUUsj.ttf", "3e699ead1876244fa392243054ddefe7cf631b488438828a8a100731a22ab995"),
    "space-grotesk-600.ttf": (f"{BASE}/spacegrotesk/v22/V8mQoQDjQSkFtoMM3T6r8E7mF71Q-gOoraIAEj42Vksj.ttf", "6c0346b8d297ebdc225832833e03e884a26ad99d265ecd3924d46e1ba285ea87"),
    "space-grotesk-700.ttf": (f"{BASE}/spacegrotesk/v22/V8mQoQDjQSkFtoMM3T6r8E7mF71Q-gOoraIAEj4PVksj.ttf", "3e756954468ff1cb302dae0414262e72f76a67d87bef3fa1f3226cd0fb9b2d85"),
}
LICENSES = {
    "ibm-plex-mono-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/OFL.txt",
    "space-grotesk-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/spacegrotesk/OFL.txt",
}


def download(url: str) -> bytes:
    with urlopen(url, timeout=60) as response:
        return response.read()


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in FILES.items():
        target = DEST / name
        if target.exists() and sha256(target.read_bytes()).hexdigest() == expected:
            continue
        payload = download(url)
        actual = sha256(payload).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Font hash mismatch for {name}: {actual}")
        target.write_bytes(payload)
        print(f"Fetched {name}")
    for name, url in LICENSES.items():
        target = DEST / name
        if not target.exists():
            target.write_bytes(download(url))
            print(f"Fetched {name}")


if __name__ == "__main__":
    main()
