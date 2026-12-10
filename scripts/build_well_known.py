#!/usr/bin/env python3
"""Build the Agent Skills discovery files served at www.paubox.com/.well-known/agent-skills/.

Reads every skill in skills/ and writes, into well-known/agent-skills/:
  - index.json             the discovery index (Agent Skills Discovery RFC v0.2.0)
  - <name>.tar.gz          one archive per skill that has supporting files
  - <name>/SKILL.md        a copy of SKILL.md for a skill that is a single file

Output is reproducible: the same skill files always give the same bytes and
so the same digests. Run it after changing anything in skills/:

    python3 scripts/build_well_known.py

With --check it changes nothing and exits 1 if the committed files are stale.
An existing archive whose contents still match its skill is kept byte for byte,
so the check passes on any machine, whatever its zlib build.
"""

import gzip
import hashlib
import io
import json
import re
import shutil
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "paubox" / "skills"
OUT = ROOT / "well-known" / "agent-skills"
URL_BASE = "/.well-known/agent-skills"
SCHEMA = "https://schemas.agentskills.io/discovery/0.2.0/schema.json"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError("no YAML frontmatter")
    fields = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if km:
            value = km.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] == '"':
                # YAML double-quoted: \" and \\ are escapes (the plugin directory
                # requires descriptions in this form).
                value = re.sub(r'\\(["\\])', r"\1", value[1:-1])
            elif len(value) >= 2 and value[0] == value[-1] == "'":
                value = value[1:-1].replace("''", "'")
            fields[km.group(1)] = value
    return fields


def skill_members(skill_dir):
    """The (path, bytes) pairs a skill's archive holds; None marks a directory."""
    members = []
    for path in sorted(skill_dir.rglob("*")):
        if path.name.startswith(".") or path.is_symlink():
            continue
        rel = path.relative_to(skill_dir).as_posix()
        members.append((rel, None if path.is_dir() else path.read_bytes()))
    return members


def archive_members(data):
    """The (path, bytes) pairs inside an existing .tar.gz, or None if unreadable."""
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            out = []
            for m in tar.getmembers():
                name = m.name[2:] if m.name.startswith("./") else m.name
                if name in ("", "."):
                    continue
                out.append((name, None if m.isdir() else tar.extractfile(m).read()))
            return sorted(out)
    except (tarfile.TarError, OSError, EOFError):
        return None


def build_archive(skill_dir):
    """Deterministic .tar.gz of the skill directory, files at the archive root.

    The tar stream is deterministic, but gzip output depends on the zlib build
    (zlib vs zlib-ng), so the same files can compress to different bytes on
    different machines. build() therefore reuses an existing archive whenever
    its contents still match the skill, and digests whatever bytes it serves.
    """
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for path in sorted(skill_dir.rglob("*")):
            if path.name.startswith(".") or path.is_symlink():
                continue
            info = tarfile.TarInfo(path.relative_to(skill_dir).as_posix())
            info.mtime = 0
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            if path.is_dir():
                info.type = tarfile.DIRTYPE
                info.mode = 0o755
                tar.addfile(info)
            else:
                data = path.read_bytes()
                info.size = len(data)
                info.mode = 0o644
                tar.addfile(info, io.BytesIO(data))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", compresslevel=9, mtime=0, filename="") as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def build():
    """Return {relative path: bytes} for every file that belongs in OUT."""
    files, entries = {}, []
    for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            raise SystemExit(f"{name}: missing SKILL.md")
        fm = frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm.get("name") != name:
            raise SystemExit(f"{name}: frontmatter name {fm.get('name')!r} must match the folder name")
        if not NAME_RE.match(name) or len(name) > 64:
            raise SystemExit(f"{name}: invalid skill name")
        desc = fm.get("description", "")
        if not desc or len(desc) > 1024:
            raise SystemExit(f"{name}: description must be 1-1024 characters (is {len(desc)})")

        others = [p for p in skill_dir.rglob("*") if p.is_file() and p != skill_md and not p.name.startswith(".")]
        if others:
            rel, kind = f"{name}.tar.gz", "archive"
            current = OUT / rel
            data = current.read_bytes() if current.is_file() else None
            if data is None or archive_members(data) != sorted(skill_members(skill_dir)):
                data = build_archive(skill_dir)
        else:
            rel, data, kind = f"{name}/SKILL.md", skill_md.read_bytes(), "skill-md"
        files[rel] = data
        entries.append({
            "name": name,
            "type": kind,
            "description": desc,
            "url": f"{URL_BASE}/{rel}",
            "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
        })

    index = {"$schema": SCHEMA, "skills": entries}
    files["index.json"] = (json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return files


def existing():
    if not OUT.exists():
        return {}
    return {p.relative_to(OUT).as_posix(): p.read_bytes() for p in OUT.rglob("*") if p.is_file()}


def main():
    check = "--check" in sys.argv[1:]
    want, have = build(), existing()
    if check:
        stale = sorted(k for k in set(want) | set(have) if want.get(k) != have.get(k))
        if stale:
            print("well-known/agent-skills is out of date:", *stale, sep="\n  ")
            print("Run: python3 scripts/build_well_known.py")
            return 1
        print("well-known/agent-skills is up to date.")
        return 0
    if OUT.exists():
        shutil.rmtree(OUT)
    for rel, data in want.items():
        path = OUT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"Wrote {len(want)} files to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
