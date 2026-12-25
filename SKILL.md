---
name: repo-aldi-finalise
description: Finish or tidy one of Aldi's GitHub repositories (aldirafa/*) to the house standard - README with banner and badges, LICENSE, docs/wiki synced to the GitHub wiki, CI, NuGet or Tauri release workflow, Ko-fi link, repo description and topics. Use for /repo-aldi-finalise and whenever Aldi asks to finalise, rapikan, beresin, lengkapi or standardise a repo, to set up a new project from the template, or to add or fix badges, wiki sync, CI, licence or NuGet release in one, even if only one of these is named.
---

# Finalise a repo

Bring the current repository to the same standard as Aldi's other repos. Detect what kind of project it is, fill in what is missing, and leave good work that is already there alone. Works on new repos and old ones. Talk to Aldi in the language they use.

If Aldi names only one part ("benerin badge-nya"), do that part, not the whole list.

## 1. Audit

Fetch first. A stale checkout makes finished work look missing.

```
git fetch origin
python3 <skill-dir>/scripts/audit.py <repo-dir>      # "python" on Windows
```

The audit only reads. If it says the checkout is behind the default branch, start the work branch from `origin/<default>` and audit again. Then get what lives only on GitHub:

```
gh api repos/OWNER/REPO --jq '{description,topics,homepage,has_wiki,private,license:.license.spdx_id}'
```

Read the README, the project files and the existing workflows yourself too: the script finds gaps, it does not judge quality. Look for `CLAUDE.md` or `AGENTS.md` and follow them.

## 2. Ask once

Show the gaps as a short table, then ask everything in one go. Ask only what is still open:

- **Licence**, if there is none or it contradicts the package metadata. Never pick it yourself, because Aldi's repos use MIT, GPL-3.0, AGPL-3.0, Apache-2.0 and all-rights-reserved on purpose. Libraries have usually been MIT and school apps AGPL-3.0; offer that as the suggestion. The template ships with MIT, so confirm it in a repo made from the template. Check whether the work belongs to someone else as well (campus, client, co-author): then the holder may not be Aldi alone.
- **Description and topics**: propose the exact text.
- **README**: a full redesign, or keep the text and only add what is missing?
- **Ko-fi**: only if the repo has no Ko-fi link and is a personal project. Leave it out of school, campus and client work unless Aldi wants it.

A gap can be deliberate. If Aldi says to leave something, leave it and don't raise it again.

## 3. Do the work on a branch

In a repo made from the template, replace every `__PLACEHOLDER__` in the README and wiki first.

Never commit to the default branch. Commit and push as the session's rules allow, and open a pull request only if asked.

Workflow files are in `assets/workflows/`. Replace every `__PLACEHOLDER__`, set the branch to the repo's real default (some old repos use `master`), and drop steps for scripts the project lacks. If a workflow for that job already exists and works, fix its gaps instead of replacing it: some have project-specific steps, such as smoke tests or a check for game assets.

| Project | CI | Release | Read |
|---|---|---|---|
| .NET library or app | `ci-dotnet.yml` | `release-nuget.yml`, only if it is a package | `references/dotnet.md` |
| Next.js on Vercel | `ci-next.yml` | none, Vercel deploys from Git | `references/web.md` |
| Tauri | `ci-tauri.yml` | `release-tauri.yml` | `references/web.md` |
| Anything else | write a small one from its own build and test commands | ask | |

- **LICENSE**: copy the official text from `assets/licenses/`; for any other licence get it from https://spdx.org/licenses/. MIT comes with `[year] [fullname]`: fill in the year of the first commit and `Aldian Hudaya`. Leave the text of the others as is. Match `PackageLicenseExpression` or `license` in `package.json`.
- **Wiki**: pages in `docs/wiki/`, with `Home.md` and `_Sidebar.md`, plus `wiki.yml`. The sync deletes wiki pages that are not in the folder. So before adding it to an old repo, clone `OWNER/REPO.wiki.git` and compare; bring over pages that exist only there. If pages are in `wiki/`, move them with `git mv` and update everything that points to the old path. Write pages from the real code; a short true wiki beats a long padded one.
- **README**: use the `beautify-github-readme` skill, with the banner in `assets/readme/`. If it is not installed, write a plain README and say so. Badges and Ko-fi: `references/badges.md`.
- **Language**: Indonesian for apps for Indonesian schools and teachers, English for libraries and tools. Translate workflow names, comments and messages to match.
- **Secrets**: if the audit finds a tracked `.env` or key, stop and tell Aldi first. Deleting the file does not remove it from history; the key has to be replaced.

## 4. Check

- Run the same commands as the CI workflow, locally, in a fresh clone so that leftover build output doesn't hide a failure. A new CI that is red on day one is not finished. If it fails on problems that were already there, report them; don't weaken the check or start a large fix unasked.
- Check that the YAML parses and no `__` placeholders are left.
- Run the audit again.
- Look at a rendered image of any new banner.

## 5. GitHub settings, after approval

Only after Aldi has approved the exact text:

```
gh api -X PATCH repos/OWNER/REPO -f description='...' -f homepage='https://...'
gh api -X PUT repos/OWNER/REPO/topics -f 'names[]=dotnet' -f 'names[]=vbnet'
```

The topics call replaces the whole list, so include the ones to keep. Topics are lowercase with hyphens, at most 20. Homepage: the live site for web apps, otherwise the wiki. If the session is not allowed to change settings, give Aldi the text and say it goes in the gear icon next to **About**.

## 6. Hand over

Never create or push a version tag, publish a package or make a release. A published NuGet version cannot be replaced, so that step is Aldi's.

Finish with what changed, what was checked, and what only Aldi can do. Include just what applies:

1. **First wiki page**: open the repo's Wiki tab and save any page once. GitHub creates the wiki's git repo only then, and `wiki.yml` fails until it exists. Then run the workflow from the Actions tab.
2. **Trusted Publishing** on nuget.org: values in `references/dotnet.md`.
3. **Vercel**: import the repo once at vercel.com/new and set the environment variables there.
4. **Release**: the tag command, for when Aldi is ready.
