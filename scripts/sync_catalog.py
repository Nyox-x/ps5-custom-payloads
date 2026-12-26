#!/usr/bin/env python3
"""Sync upstream GitHub Releases into a PS5 Payload Manager custom repository manifest."""

import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "sources.json"
MANIFEST_FILE = ROOT / "payloads.json"
README_FILE = ROOT / "README.md"
MIRROR_DIR = ROOT / "mirror_assets"

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
SELF_REPO = os.environ.get("GITHUB_REPOSITORY") or ""


def make_headers(accept="application/vnd.github+json"):
    h = {
        "User-Agent": "ps5-custom-payloads-sync/1.0",
        "Accept": accept,
    }
    if GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return h


def http_get_json(url, timeout=25):
    req = urllib.request.Request(url, headers=make_headers())
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def http_download_bytes(url, timeout=90):
    req = urllib.request.Request(url, headers=make_headers(accept="application/octet-stream"))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def pick_release(releases, include_prerelease=False, asset_regex=None):
    pat = re.compile(asset_regex, re.IGNORECASE) if asset_regex else None
    ordered = sorted(
        releases,
        key=lambda r: (r.get("published_at") or r.get("created_at") or ""),
        reverse=True,
    )
    for rel in ordered:
        if rel.get("draft"):
            continue
        if rel.get("prerelease") and not include_prerelease:
            continue
        assets = rel.get("assets") or []
        for asset in assets:
            name = asset.get("name") or ""
            if pat:
                if pat.search(name):
                    return rel, asset
            elif name.lower().endswith((".elf", ".bin")):
                return rel, asset
    return None, None


def detect_readme_url(repo):
    try:
        info = http_get_json(f"https://api.github.com/repos/{repo}")
        branch = info.get("default_branch") or "main"
        return f"https://raw.githubusercontent.com/{repo}/{branch}/README.md", info.get("description") or ""
    except Exception:
        return f"https://raw.githubusercontent.com/{repo}/main/README.md", ""


def extract_from_zip(raw_bytes, extract_file):
    import io
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        names = zf.namelist()
        target = None
        for n in names:
            if n.lower().endswith("/" + extract_file.lower()) or n.lower() == extract_file.lower():
                target = n
                break
        if not target:
            raise ValueError(f"extract_file '{extract_file}' not found in zip: {names[:10]}")
        return zf.read(target)


def load_existing_manifest():
    if not MANIFEST_FILE.exists():
        return {}
    try:
        data = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
        return {p["id"]: p for p in data.get("payloads", []) if isinstance(p, dict) and p.get("id")}
    except Exception:
        return {}


def render_readme(catalog_name, payloads):
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    raw_url = (
        f"https://github.com/{SELF_REPO}/releases/download/catalog/payloads.json"
        if SELF_REPO
        else "https://github.com/<owner>/<repo>/releases/download/catalog/payloads.json"
    )
    lines = [
        f"# {catalog_name}",
        "",
        "Auto-synced custom repository for **PS5 Payload Manager (`pldmgr`)**, updated automatically via GitHub Actions.",
        "",
        "## Add to PS5 Payload Manager",
        "",
        "1. Open `pldmgr` dashboard (`http://<PS5-IP>:8084`).",
        "2. Go to **Settings -> Manage Sources -> Add Source**.",
        f"3. Paste: `{raw_url}`",
        "",
        f"## Tracked Payloads ({len(payloads)})",
        "",
        f"_Last synced: {now_str}_",
        "",
        "| ID | Name | Version | Updated | Upstream |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for p in payloads:
        src = p.get("source") or ""
        repo_label = src.replace("https://github.com/", "").replace("/releases", "")
        lines.append(
            f"| `{p['id']}` | {p['name']} | `{p.get('version', '-')}` | {p.get('last_update', '-')} | [{repo_label}]({src}) |"
        )
    lines.extend([
        "",
        "## Adding or Removing a Plugin",
        "",
        "Edit `sources.json` (even directly in the GitHub web editor) and commit. GitHub Actions will automatically re-sync `payloads.json`.",
        "",
    ])
    return "\n".join(lines)


def main():
    cfg = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    catalog_name = cfg.get("name") or "Custom PS5 Payloads"
    mirror_tag = cfg.get("mirror_tag") or "payloads-mirror"
    entries = cfg.get("entries") or []

    existing = load_existing_manifest()
    if MIRROR_DIR.exists():
        for f in MIRROR_DIR.iterdir():
            if f.is_file():
                f.unlink()

    payloads = []
    errors = []

    for entry in entries:
        pid = entry["id"]
        repo = entry["repo"]
        include_pre = bool(entry.get("include_prerelease", False))
        asset_regex = entry.get("asset_regex")
        extract_file = entry.get("extract_file")

        print(f"[SYNC] {pid} ({repo}) ...", flush=True)
        try:
            releases = http_get_json(f"https://api.github.com/repos/{repo}/releases?per_page=10")
            if not isinstance(releases, list):
                raise RuntimeError(f"unexpected releases payload: {type(releases)}")
            rel, asset = pick_release(releases, include_prerelease=include_pre, asset_regex=asset_regex)
            if not rel or not asset:
                raise RuntimeError(f"no matching release/asset for regex={asset_regex!r} pre={include_pre}")

            version = (rel.get("tag_name") or "").strip()
            pub_raw = rel.get("published_at") or rel.get("created_at") or ""
            last_update = pub_raw[:10] if len(pub_raw) >= 10 else ""
            upstream_url = asset["browser_download_url"]
            asset_name = asset["name"]
            author = repo.split("/")[0]

            prev = existing.get(pid)
            reuse_cache = (
                prev
                and not extract_file
                and prev.get("version") == version
                and prev.get("url") == upstream_url
                and prev.get("checksum")
                and len(prev["checksum"]) == 64
            )

            if reuse_cache:
                checksum = prev["checksum"]
                final_url = upstream_url
                final_filename = prev["filename"]
                details_url = prev.get("details_url") or f"https://raw.githubusercontent.com/{repo}/main/README.md"
                desc = entry.get("description") or prev.get("description") or ""
                print(f"  -> unchanged {version} (cached sha256={checksum[:12]}...)", flush=True)
            else:
                print(f"  -> downloading {asset_name} ({asset.get('size', 0)}B) for sha256 ...", flush=True)
                raw_bytes = http_download_bytes(upstream_url)
                if extract_file:
                    elf_bytes = extract_from_zip(raw_bytes, extract_file)
                    checksum = hashlib.sha256(elf_bytes).hexdigest()
                    safe_ver = re.sub(r"[^A-Za-z0-9._-]+", "_", version)
                    final_filename = f"{pid}_{safe_ver}.elf"
                    MIRROR_DIR.mkdir(parents=True, exist_ok=True)
                    (MIRROR_DIR / final_filename).write_bytes(elf_bytes)
                    if not SELF_REPO:
                        raise RuntimeError("GITHUB_REPOSITORY env required when extract_file is used")
                    final_url = f"https://github.com/{SELF_REPO}/releases/download/{mirror_tag}/{final_filename}"
                else:
                    checksum = hashlib.sha256(raw_bytes).hexdigest()
                    final_filename = entry.get("filename") or asset_name
                    final_url = upstream_url
                details_url, repo_desc = detect_readme_url(repo)
                desc = entry.get("description") or repo_desc
                print(f"  -> updated {version} (sha256={checksum[:12]}...)", flush=True)

            item = {
                "id": pid,
                "name": entry.get("name") or pid,
                "filename": final_filename,
                "url": final_url,
                "version": version,
                "last_update": last_update,
                "category": entry.get("category") or "Utilities & Tools",
                "description": desc,
                "checksum": checksum,
                "author": author,
                "source": f"https://github.com/{repo}/releases",
                "details_url": details_url,
            }
            payloads.append(item)
        except Exception as e:
            msg = f"{pid} ({repo}): {e}"
            print(f"  [WARN] {msg}", file=sys.stderr, flush=True)
            errors.append(msg)
            if pid in existing:
                print(f"  -> keeping previous cached entry for {pid}", flush=True)
                payloads.append(existing[pid])

    # Sort by last_update desc, then id asc
    payloads.sort(key=lambda x: (x.get("last_update") or "", x.get("id") or ""), reverse=True)

    manifest = {
        "name": catalog_name,
        "payloads": payloads,
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    README_FILE.write_text(render_readme(catalog_name, payloads), encoding="utf-8")

    print(f"\nDone: {len(payloads)} payloads written, {len(errors)} warnings.")
    if not payloads:
        sys.exit(1)


if __name__ == "__main__":
    main()
