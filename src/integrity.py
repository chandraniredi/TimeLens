"""Identify the saved inputs and evidence independent of OS and numerical library."""
from difflib import unified_diff
from hashlib import sha256
from audit import ROOT, require


def file_hash(path):
    # An existing Windows checkout can retain CRLF from before .gitattributes.
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def manifest_text(entries):
    # Sort the exact strings we write. Windows Path ordering folds case,
    # putting analysis/matched.csv before DESIGN.md on an unchanged checkout.
    rows = sorted((path.as_posix(), digest) for path, digest in entries)
    return "".join(f"{digest}  {name}\n" for name, digest in rows)


def fingerprint():
    paths = [ROOT/"PROTOCOL.md", ROOT/"DESIGN.md", ROOT/"requirements.txt"]
    for folder in ("data", "extension", "results", "analysis"):
        paths.extend((ROOT/folder).glob("*.csv"))
    paths.append(ROOT/"extension"/"forecast.sha256")
    return manifest_text((p.relative_to(ROOT), file_hash(p)) for p in paths)


def check():
    saved = (ROOT/"evidence.sha256").read_text(encoding="ascii")
    actual = fingerprint()
    if actual != saved:
        diff = unified_diff(saved.splitlines(keepends=True), actual.splitlines(keepends=True),
                            fromfile="evidence.sha256", tofile="local files", n=0)
        raise ValueError("Evidence differs. Inspect git status and git diff.\n" + "".join(diff))
    expected = (ROOT/"extension"/"forecast.sha256").read_text(encoding="ascii").split()[0]
    require(file_hash(ROOT/"extension"/"forecasts.csv") == expected,
            "Saved forecast file has changed")
