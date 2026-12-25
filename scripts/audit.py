#!/usr/bin/env python3
"""Read-only audit of a repository against the house standard. Usage: audit.py [repo-dir]"""
import json, re, subprocess, sys
from pathlib import Path

NUGET_USER = "oichidan"
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
rows = []


def git(*args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else ""


def read(path):
    return (root / path).read_text(encoding="utf-8-sig", errors="replace")


def add(status, area, note):
    rows.append((status, area, note))


if not git("rev-parse", "--git-dir"):
    sys.exit(f"{root} is not a git repository")

files = [f for f in git("-c", "core.quotepath=off", "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
         if (root / f).is_file()]
tracked = set(git("-c", "core.quotepath=off", "ls-files").splitlines())

# Branch
default = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD").removeprefix("origin/")
if not default:
    default = next((b for b in ("main", "master") if git("rev-parse", "--verify", f"origin/{b}")), "")
behind = git("rev-list", "--count", f"HEAD..origin/{default}") if default else ""
if behind not in ("", "0"):
    add("FIX", "Branch", f"checkout is {behind} commit(s) behind origin/{default}: results below may be out of date")

# Project type
stacks, packages, licences = [], [], set()
projects = [f for f in files if re.search(r"\.(vb|cs|fs)proj$", f)]
if projects:
    stacks.append(".NET")
for p in projects:
    text = read(p)
    if m := re.search(r"<PackageId>([^<]+)</PackageId>", text):
        packages.append((p, m[1]))
        lic = re.search(r"<PackageLicenseExpression>([^<]+)<", text)
        if lic:
            licences.add(lic[1])
        missing = [t for t in ("Description", "PackageTags", "PackageReadmeFile", "PackageProjectUrl", "RepositoryUrl",
                               "PackageLicenseExpression") if f"<{t}>" not in text]
        # Metadata may be shared through Directory.Build.props.
        props = "".join(read(f) for f in files if f.endswith("Directory.Build.props"))
        missing = [t for t in missing if f"<{t}>" not in props]
        add("MISSING" if missing else "OK", "Package", f"{m[1]} ({p})" + (f": no {', '.join(missing)}" if missing else ""))
pkg = {}
if "package.json" in files:
    pkg = json.loads(read("package.json"))
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    if "next" in deps:
        stacks.append("Next.js")
    if pkg.get("license"):
        licences.add(pkg["license"])
if any(f.startswith("src-tauri/") for f in files):
    stacks.append("Tauri")
if "CMakeLists.txt" in files:
    stacks.append("CMake")

# Licence
lic = next((f for f in files if re.fullmatch(r"(LICEN[CS]E|COPYING)(\.(txt|md))?", f, re.I)), None)
if not lic:
    add("MISSING", "Licence", "no LICENSE file" + (f", but the metadata says {', '.join(sorted(licences))}" if licences else ""))
else:
    text = read(lic)
    name = next((n for pat, n in ((r"GNU AFFERO", "AGPL"), (r"GNU LESSER", "LGPL"), (r"GNU GENERAL", "GPL"),
                                  (r"Apache License", "Apache"), (r"MIT License", "MIT")) if re.search(pat, text[:1500])), "other")
    holder = re.search(r"\[(year|fullname|yyyy|name of copyright owner)\]", text.split("APPENDIX")[0])
    clash = [x for x in licences if name != "other" and not x.startswith(name)]
    if holder:
        add("FIX", "Licence", f"{lic} still has the placeholder {holder[0]}")
    elif clash:
        add("FIX", "Licence", f"{lic} looks like {name}, but the metadata says {', '.join(clash)}")
    else:
        add("OK", "Licence", f"{lic} ({name})")

# README
if "README.md" not in files or len(read("README.md").strip()) < 200:
    add("MISSING", "README", "README.md is missing or almost empty")
else:
    text = read("README.md")
    images = re.findall(r'<(?:img|source)[^>]+src(?:set)?="([^"]+)"', text) + re.findall(r"!\[[^\]]*\]\(([^)\s]+)", text)
    badge = lambda u: re.search(r"shields\.io|badge\.svg|ko-fi\.com/img", u)
    local = [i.split("#")[0].split("?")[0].removeprefix("./") for i in images if not re.match(r"https?:|data:|/", i)]
    broken = [i for i in local if i not in tracked and not (root / i).is_file()]
    banner = [i for i in images if not badge(i)]
    badges = [i for i in images if badge(i)]
    if broken:
        add("FIX", "README", f"image not found: {', '.join(broken)}")
    add("OK" if banner else "MISSING", "Banner", banner[0] if banner else "no banner or picture in the README")
    add("OK" if badges else "MISSING", "Badges", f"{len(badges)} found" if badges else "none")
    kofi = "ko-fi.com" in text or ".github/FUNDING.yml" in files
    add("OK" if kofi else "ASK", "Ko-fi", "linked" if kofi else "no link: wanted here?")
    if "__" in text and re.search(r"__[A-Z_]+__", text):
        add("FIX", "README", "template placeholders left")

# Workflows
flows = {f: read(f) for f in files if re.match(r"\.github/workflows/.+\.ya?ml$", f)}
code = {f: "\n".join(l for l in t.splitlines() if not l.lstrip().startswith("#")) for f, t in flows.items()}
for f, t in code.items():
    if re.search(r"__[A-Z_]+__", t):
        add("FIX", "Workflows", f"placeholder left in {f}")

wiki_flow = next((f for f, t in code.items() if ".wiki" in t), None)
folder = next((d for d in ("docs/wiki", "wiki") if any(f.startswith(d + "/") for f in files)), None)
if folder == "wiki":
    add("FIX", "Wiki", "pages are in wiki/, the standard is docs/wiki/")
elif folder:
    add("OK", "Wiki", f"{sum(f.startswith(folder + '/') and f.endswith('.md') for f in files)} pages in {folder}/")
else:
    add("MISSING", "Wiki", "no docs/wiki/ folder")
add("OK" if wiki_flow else "MISSING", "Wiki sync", wiki_flow or "no workflow copies the pages to the GitHub wiki")

release = [f for f, t in code.items() if re.search(r"^\s+tags:", t, re.M)]
ci = [f for f, t in code.items() if re.search(r"^\s*pull_request:|\[.*pull_request.*\]", t, re.M)]
pushed = [f for f in code if f not in release and f != wiki_flow and re.search(r"^\s+branches:", code[f], re.M)]
if ci:
    add("OK", "CI", ", ".join(ci))
elif pushed:
    add("FIX", "CI", f"{', '.join(pushed)} runs on push but not on pull requests")
else:
    add("MISSING", "CI", "no workflow runs on pull requests")
if packages or "Tauri" in stacks:
    add("OK" if release else "MISSING", "Release", ", ".join(release) or "no workflow runs on a version tag")
for f, t in code.items():
    if m := re.search(r"uses:\s*NuGet/login.*?user:\s*([^\n#]+)", t, re.S):
        user = m[1].strip()
        if user.startswith("${{") and "'" not in user:
            add("ASK", "NuGet user", f"{f} takes it from {user}; check that it is {NUGET_USER}, or write that directly")
        elif user != NUGET_USER:
            add("FIX", "NuGet user", f"{f} signs in as {user}; the nuget.org account is {NUGET_USER}")
    for b in re.findall(r"^\s+branches:\s*\[\s*([\w./-]+)\s*\]", t, re.M):
        if default and b != default:
            add("FIX", "Workflows", f"{f} runs on '{b}', but the default branch is '{default}'")

# Hygiene
add("OK" if ".gitignore" in files else "MISSING", ".gitignore", "present" if ".gitignore" in files else "none")
secret = [f for f in tracked if re.search(r"(^|/)\.env(\.(?!example|sample|template)[^/]+)?$|\.(pfx|snk|p12)$|(^|/)id_(rsa|ed25519)$", f)]
if secret:
    add("STOP", "Secrets", f"tracked: {', '.join(sorted(secret))}. Tell Aldi before anything else")

print(f"# {root.name}\n\nType: {', '.join(stacks) or 'unknown'} · default branch: {default or 'unknown'}\n")
print("| Status | Part | Detail |\n|---|---|---|")
order = {"STOP": 0, "FIX": 1, "MISSING": 2, "ASK": 3, "OK": 4}
for row in sorted(rows, key=lambda r: order[r[0]]):
    print("| " + " | ".join(c.replace("|", "\\|") for c in row) + " |")
