#!/usr/bin/env python3
"""Apply HackHerWay's shared navigation without rewriting legacy page content."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

COLLECTIONS = [
    {"id": "start", "name": "Start Here"},
    {"id": "library", "name": "Bibliotect"},
    {"id": "knowledge", "name": "Knowledge Base"},
    {"id": "domains", "name": "Cyber Domains"},
    {"id": "writing", "name": "Security Ramblings"},
    {"id": "docs", "name": "Docs & Tools"},
    {"id": "research", "name": "Research"},
    {"id": "frontend", "name": "Frontend & CodePen"},
    {"id": "interactive", "name": "Music & Interactive"},
    {"id": "reference", "name": "Reference"},
    {"id": "blog", "name": "Blog"},
    {"id": "design", "name": "Design Archive"},
]

FEATURED = {
    "glossary.html",
    "cyber-glossary.html",
    "frontend-projects/codepen-portfolio.html",
    "bibliotech/index.html",
    "blog.html",
    "hhw-docs.html",
    "cybersecurity-notebook.html",
    "beatdrop.html",
    "groovebox.html",
    "sexy-groovebox.html",
    "whoami.html",
    "contact.html",
    "acs/index.html",
    "cyberepo/cyber-domains/red-team.html",
    "security-ramblings/active-directory/blog-ad-attack-and-defense.html",
    "security-ramblings/mitre-att&ck/blog-mitre-att&ck-tactics.html",
    "vulnerability-management-and-research/list-of-va-papers.html",
}

TITLE_OVERRIDES = {
    "index.html": "HackHerWay — Unified Cyber Archive",
    "site-index.html": "Complete Site Archive — HackHerWay",
    "glossary.html": "Cybersecurity Glossary",
    "cyber-glossary.html": "Cyber Glossary — Quick Reference",
    "frontend-projects/codepen-portfolio.html": "CodePen Portfolio & Frontend Studies",
    "bibliotech/index.html": "Bibliotect — PDF & EPUB Cyber Library",
    "bibliotech/legacy-execution-notes.html": "Legacy Execution Notes — Bibliotect Archive",
    "bibliotech/index_new.html": "HackHerWay Directory — Layout Demo",
    "beatdrop.html": "BeatDrop — Music Deck",
    "groovebox.html": "HackHerWay Pro — Browser Groovebox",
    "sexy-groovebox.html": "HackBeat Pro — Browser Groovebox",
    "whoami.html": "Whoami — About HackHerWay",
    "contact.html": "Contact HackHerWay",
    "acs/index.html": "Access Control Systems",
    "docs/index.html": "YouTube Homepage Clone — Legacy Demo",
    "blog.html": "HackHerWay Docs & Blog",
    "hhw-docs.html": "HackHerWay Documentation Hub",
    "cybersecurity-notebook.html": "Cybersecurity Notebook",
    "cyberpedia/active-directory/kerberos/kerberoasting/index.html": "Kerberoasting — Cyberpedia",
    "security-ramblings/active-directory/blog-ad-attack-and-defense.html": "Active Directory Attack & Defense",
    "vulnerability-management-and-research/list-of-va-papers.html": "Vulnerability Assessment Research Papers",
}

ACRONYMS = {
    "ad": "AD", "ads": "ADs", "api": "API", "apis": "APIs", "aws": "AWS",
    "c2": "C2", "cac": "CAC", "cissp": "CISSP", "cloud": "Cloud", "cnss": "CNSS",
    "cnsi": "CNSI", "css": "CSS", "cve": "CVE", "cvss": "CVSS", "db": "DB",
    "ddos": "DDoS", "dns": "DNS", "dos": "DoS", "epub": "EPUB", "faq": "FAQ",
    "ficam": "FICAM", "html": "HTML", "html5": "HTML5", "http": "HTTP",
    "https": "HTTPS", "iam": "IAM", "icam": "ICAM", "iot": "IoT", "ip": "IP",
    "ips": "IPS", "javascript": "JavaScript", "kerberos": "Kerberos", "linux": "Linux",
    "llm": "LLM", "malware": "Malware", "mitre": "MITRE", "mp3": "MP3",
    "nmap": "Nmap", "osint": "OSINT", "pdf": "PDF", "php": "PHP", "piv": "PIV",
    "pki": "PKI", "red": "Red", "siem": "SIEM", "soc": "SOC", "sql": "SQL",
    "ssh": "SSH", "stig": "STIG", "stigs": "STIGs", "tls": "TLS", "top": "Top",
    "va": "VA", "vpn": "VPN", "wot": "WoT", "y2k": "Y2K", "zero": "Zero",
}

SKIP_SHELL = {"index.html", "site-index.html", "404.html"}


def read_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252"), "cp1252"


def strip_markup(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def is_placeholder(source: str) -> bool:
    """Detect empty legacy files without treating interactive/media pages as empty."""
    without_shell = re.sub(r"<noscript><nav class=\"hhw-nojs-home\".*?</nav></noscript>", " ", source, flags=re.I | re.S)
    without_shell = re.sub(r"<(?:meta|link|script)\b[^>]*(?:hhw-site-shell|assets/site(?:-catalog)?\.(?:css|js))[^>]*>(?:</script>)?", " ", without_shell, flags=re.I | re.S)
    if re.search(r"<(?:img|svg|video|audio|iframe|canvas|form|input|object|embed)\b", without_shell, re.I):
        return False
    if re.search(r"<meta[^>]+http-equiv=[\"']?refresh", without_shell, re.I):
        return False
    without_code = re.sub(r"<head\b.*?</head\s*>", " ", without_shell, flags=re.I | re.S)
    without_code = re.sub(r"<title[^>]*>.*?</title\s*>", " ", without_code, flags=re.I | re.S)
    without_code = re.sub(r"<(?:script|style)\b.*?</(?:script|style)\s*>", " ", without_code, flags=re.I | re.S)
    return len(strip_markup(without_code)) < 12


def humanize(path: str) -> str:
    parts = Path(path).parts
    stem = Path(path).stem
    if stem.lower() in {"index", "index_new"} and len(parts) > 1:
        stem = parts[-2]
    words = re.sub(r"[-_]+", " ", stem)
    words = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", words)
    result = []
    for word in words.split():
        lower = word.lower()
        result.append(ACRONYMS.get(lower, word.capitalize()))
    return " ".join(result) or "Untitled Page"


def page_title(path: str, source: str) -> str:
    if path in TITLE_OVERRIDES:
        return TITLE_OVERRIDES[path]
    title_match = re.search(r"<title[^>]*>(.*?)</title\s*>", source, re.I | re.S)
    if title_match:
        title = strip_markup(title_match.group(1))
        if title and title.lower() not in {"bootstrap template", "document", "untitled"}:
            return title[:180]
    h1_match = re.search(r"<h1[^>]*>(.*?)</h1\s*>", source, re.I | re.S)
    if h1_match:
        title = strip_markup(h1_match.group(1))
        if title:
            return title[:180]
    return humanize(path)


def collection_for(path: str) -> str:
    lower = path.lower()
    if lower == "bibliotech/index_new.html":
        return "design"
    if lower.startswith("bibliotech/"):
        return "library"
    if lower.startswith(("cyberpedia/", "cybersecurity-knowledgebase/")):
        return "knowledge"
    if lower.startswith("cyberepo/"):
        return "domains"
    if lower.startswith("security-ramblings/"):
        return "writing"
    if lower.startswith("vulnerability-management-and-research/"):
        return "research"
    if lower.startswith(("frontend-projects/", "project/", "🩷my-codepen-portfolio🩷/")):
        return "frontend"
    if lower in {"docs/index.html", "docs/ytclone/index.html"}:
        return "design"
    if lower.startswith("docs/"):
        return "docs"
    if lower.startswith("blog/blog-layouts-and-templates/") or lower.startswith("blog/cards-and-grids/") or lower.startswith("blog/accordions/") or lower.startswith("blog/documentation-pages/"):
        return "design"
    if lower.startswith("blog/"):
        return "blog"
    if lower.startswith("acs/"):
        return "knowledge"
    if lower in {"beatdrop.html", "groovebox.html", "sexy-groovebox.html", "scrospizzle.html", "quantum.html", "od.html", "tappyloaf.html", "ding.html", "dnb-machine.html"}:
        return "interactive"
    if "glossary" in lower or lower in {"awesome-hacker-search-engines.html", "hacking-methodology.html", "playbooks.html", "playbooks1.html", "hhw-clean.html"}:
        return "reference"
    if lower in {"hackherwayhome.html", "hhw2.html", "cardgrid.html", "listtest.html", "decrypting-hero.html", "decrypting-hero-loop.html"}:
        return "design"
    return "start"


def generate_library_catalog(root: Path) -> None:
    documents = []
    for path in sorted(root.rglob("*.pdf"), key=lambda item: item.as_posix().lower()):
        rel = path.relative_to(root).as_posix()
        parts = Path(rel).parts
        category = parts[1] if len(parts) > 2 else "miscellaneous"
        title = re.sub(r"\s+", " ", re.sub(r"[-_]+", " ", path.stem)).strip()
        if re.fullmatch(r"#?\d+", title):
            title = f'{path.parent.name.replace("-", " ").title()} — Document {title}'
        documents.append({"path": rel, "title": title or path.name, "category": category})
    output_path = root / "assets" / "library-catalog.js"
    if not documents and output_path.exists():
        existing = output_path.read_text(encoding="utf-8")
        match = re.search(r"window\.HHW_LIBRARY = (.*);\s*$", existing, re.S)
        if match:
            documents = json.loads(match.group(1))
    output = "window.HHW_LIBRARY = " + json.dumps(documents, ensure_ascii=False, separators=(",", ":")) + ";\n"
    output_path.write_text(output, encoding="utf-8")
    print(f"Cataloged {len(documents)} library documents")


def prepare_special_pages(root: Path) -> None:
    """Make content-preserving repairs that are awkward to express as global rules."""
    bibliotech = root / "bibliotech" / "index.html"
    legacy = root / "bibliotech" / "legacy-execution-notes.html"
    if bibliotech.exists() and not legacy.exists():
        original, encoding = read_text(bibliotech)
        if "data-hhw-library" not in original:
            legacy.write_text(original, encoding=encoding)
    template = root / "scripts" / "bibliotech-index.template.html"
    if template.exists():
        content, encoding = read_text(template)
        if not bibliotech.exists() or bibliotech.read_bytes() != template.read_bytes():
            bibliotech.write_text(content, encoding=encoding)

    for name in ("style.css", "script.js"):
        source = root / "frontend-projects" / "portfolio" / name
        target = root / "frontend-projects" / name
        if source.exists() and not target.exists():
            target.write_bytes(source.read_bytes())

    ad_styles = root / "security-ramblings" / "active-directory" / "style.css"
    shared_styles = root / "security-ramblings" / "styles.css"
    if shared_styles.exists() and not ad_styles.exists():
        ad_styles.write_bytes(shared_styles.read_bytes())

    old_sidebar = """  if (window.innerWidth > 1024) {
    document.querySelector('.content-wrapper').style.display = 'flex';
    document.querySelector('aside').style.display = 'block';
  }"""
    new_sidebar = """  if (window.innerWidth > 1024) {
    const contentWrapper = document.querySelector('.content-wrapper');
    const legacySidebar = document.querySelector('aside');
    if (contentWrapper) contentWrapper.style.display = 'flex';
    if (legacySidebar) legacySidebar.style.display = 'block';
  }"""
    old_background = "background: url('https://i.imgur.com/g3rdpAo.gif') center/cover no-repeat;"
    old_background_spaced = "background: url('https://i.imgur.com/g3rdpAo.gif') center / cover no-repeat;"
    new_background = "background: radial-gradient(circle at 25% 20%, rgba(254, 9, 66, 0.18), transparent 32rem), radial-gradient(circle at 75% 80%, rgba(255, 209, 220, 0.09), transparent 28rem);"
    for rel in (
        "frontend-projects/codepen-portfolio.html",
        "frontend-projects/portfolio/codepen-portfolio.html",
        "frontend-projects/style.css",
        "frontend-projects/portfolio/style.css",
    ):
        path = root / rel
        if not path.exists():
            continue
        source, encoding = read_text(path)
        updated = source.replace(old_sidebar, new_sidebar)
        updated = updated.replace(old_background, new_background).replace(old_background_spaced, new_background)
        if rel.endswith("codepen-portfolio.html"):
            depth = len(Path(rel).parts) - 1
            updated = updated.replace('<link rel="shortcut icon" href="https://i.imgur.com/pheSvKs.png">', f'<link rel="shortcut icon" href="{"../" * depth}favicon.ico">')
        if updated != source:
            path.write_text(updated, encoding=encoding, errors="xmlcharrefreplace")


def generate_catalog(root: Path) -> None:
    pages = []
    for path in sorted(root.rglob("*.html"), key=lambda item: item.as_posix().lower()):
        rel = path.relative_to(root).as_posix()
        if rel == "404.html" or rel.startswith(("scripts/", ".github/")):
            continue
        source, _ = read_text(path)
        collection = collection_for(rel)
        pages.append({
            "path": rel,
            "title": page_title(rel, source),
            "collection": collection,
            "keywords": " ".join(Path(rel).parts[:-1]).replace("-", " "),
            **({"placeholder": True} if is_placeholder(source) else {}),
            **({"featured": True} if rel in FEATURED and not is_placeholder(source) else {}),
        })
    payload = {"collections": COLLECTIONS, "pages": pages}
    output = "/* Generated from the repository file inventory. */\nwindow.HHW_CATALOG = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (root / "assets" / "site-catalog.js").write_text(output, encoding="utf-8")
    print(f"Cataloged {len(pages)} pages in {len(COLLECTIONS)} collections")


def normalize_title(rel: str, source: str) -> str:
    if rel not in TITLE_OVERRIDES:
        return source
    title = html.escape(TITLE_OVERRIDES[rel])
    if re.search(r"<title[^>]*>.*?</title\s*>", source, re.I | re.S):
        return re.sub(r"<title[^>]*>.*?</title\s*>", f"<title>{title}</title>", source, count=1, flags=re.I | re.S)
    return source


def ensure_charset(source: str, encoding: str = "utf-8") -> str:
    if re.search(r"<meta[^>]+charset\s*=", source, re.I) or re.search(r"<meta[^>]+http-equiv=[\"']?content-type", source, re.I):
        return source
    charset = f'<meta charset="{encoding}">'
    if re.search(r"<head\b[^>]*>", source, re.I):
        return re.sub(r"<head\b[^>]*>", lambda match: match.group(0) + "\n" + charset, source, count=1, flags=re.I)
    if re.search(r"<!doctype[^>]*>", source, re.I):
        return re.sub(r"<!doctype[^>]*>", lambda match: match.group(0) + "\n" + charset, source, count=1, flags=re.I)
    return charset + "\n" + source


def injection_for(root: Path, path: Path, source: str) -> str:
    rel = path.relative_to(root).as_posix()
    depth = len(Path(rel).parts) - 1
    prefix = "../" * depth
    title = page_title(rel, source)
    assets = [
        '<meta name="hhw-site-shell" content="1">',
    ]
    if not re.search(r"<meta[^>]+name=[\"']viewport[\"']", source, re.I):
        assets.append('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
    if not re.search(r"<title[^>]*>.*?</title\s*>", source, re.I | re.S):
        assets.append(f"<title>{html.escape(title)} — HackHerWay</title>")
    assets.extend([
        f'<link rel="stylesheet" href="{prefix}assets/site.css">',
        f'<script src="{prefix}assets/site-catalog.js" defer></script>',
        f'<script src="{prefix}assets/site.js" defer></script>',
    ])
    return "\n" + "\n".join(assets) + "\n"


def no_script_home(path: Path, root: Path) -> str:
    rel = path.relative_to(root).as_posix()
    prefix = "../" * (len(Path(rel).parts) - 1)
    return (
        '<noscript><nav class="hhw-nojs-home" aria-label="Site navigation">'
        f'<a href="{prefix}index.html">← HackHerWay home</a> · '
        f'<a href="{prefix}site-index.html">All pages</a>'
        '</nav></noscript>'
    )


def apply_shell(root: Path) -> tuple[int, int]:
    changed = 0
    skipped = 0
    for path in sorted(root.rglob("*.html"), key=lambda item: item.as_posix().lower()):
        rel = path.relative_to(root).as_posix()
        if rel in SKIP_SHELL or rel.startswith(("scripts/", ".github/")):
            skipped += 1
            continue
        source, encoding = read_text(path)
        original_source = source
        source = normalize_title(rel, source)
        source = ensure_charset(source, encoding)
        if 'name="hhw-site-shell"' in source or "name='hhw-site-shell'" in source:
            if source != original_source:
                path.write_text(source, encoding=encoding, errors="xmlcharrefreplace")
                changed += 1
            else:
                skipped += 1
            continue

        injection = injection_for(root, path, source)
        if re.search(r"</head\s*>", source, re.I):
            source = re.sub(r"</head\s*>", injection + "</head>", source, count=1, flags=re.I)
        elif re.search(r"<body\b[^>]*>", source, re.I):
            source = re.sub(r"<body\b[^>]*>", lambda match: injection + match.group(0), source, count=1, flags=re.I)
        elif re.search(r"<!doctype[^>]*>", source, re.I):
            source = re.sub(r"<!doctype[^>]*>", lambda match: match.group(0) + injection, source, count=1, flags=re.I)
        else:
            source = injection + source

        no_script = no_script_home(path, root)
        if re.search(r"<body\b[^>]*>", source, re.I):
            source = re.sub(r"<body\b[^>]*>", lambda match: match.group(0) + no_script, source, count=1, flags=re.I)
        else:
            source = no_script + source

        path.write_text(source, encoding=encoding, errors="xmlcharrefreplace")
        changed += 1
    return changed, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--generate-catalog", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    if not root.is_dir():
        raise SystemExit(f"Repository not found: {root}")
    if args.prepare:
        prepare_special_pages(root)
        generate_library_catalog(root)
    if args.generate_catalog:
        generate_catalog(root)
    if args.apply:
        changed, skipped = apply_shell(root)
        print(f"Applied shared shell to {changed} pages; skipped {skipped}")
    if not args.prepare and not args.generate_catalog and not args.apply:
        parser.error("Choose --prepare, --generate-catalog, and/or --apply")


if __name__ == "__main__":
    main()
