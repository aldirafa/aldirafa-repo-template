# Badges and Ko-fi

One centred row right under the banner. Three to five badges; each must tell the reader something true and link somewhere useful. Take the colour from the banner palette (hex without `#`) so the row looks like part of it. Always write alt text, in the README's language.

| Badge | Use when | Links to |
|---|---|---|
| NuGet version | the package is on nuget.org | package page |
| Latest release | the app has a GitHub release | `releases/latest` |
| CI status | a CI workflow exists | the workflow page |
| Wiki | the wiki has pages | `/wiki` |
| Licence | there is a LICENSE | `LICENSE` |
| Platforms | desktop app | none |
| Ko-fi | personal project, or Aldi says yes | Ko-fi page |

Don't add a badge for something that isn't there yet: a NuGet badge before the first release shows "not found". Put it in with the release and tell Aldi.

```html
<p align="center">
  <a href="https://www.nuget.org/packages/PACKAGE"><img src="https://img.shields.io/nuget/vpre/PACKAGE?label=NuGet&color=HEX" alt="NuGet version"></a>
  <a href="https://github.com/aldirafa/REPO/releases/latest"><img src="https://img.shields.io/github/v/release/aldirafa/REPO?label=download&color=HEX" alt="Latest release"></a>
  <a href="https://github.com/aldirafa/REPO/actions/workflows/ci.yml"><img src="https://github.com/aldirafa/REPO/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/aldirafa/REPO/wiki"><img src="https://img.shields.io/badge/docs-wiki-HEX" alt="Wiki"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-HEX" alt="License: MIT"></a>
  <a href="https://ko-fi.com/Y0F020WAJC"><img src="https://img.shields.io/badge/Ko--fi-support-ff5e5b?logo=ko-fi&logoColor=white" alt="Support on Ko-fi"></a>
</p>
```

Write a hyphen inside a static badge as two: `GPL--3.0`. In a private repo, shields.io cannot read the release or licence and the CI badge is visible only to people with access; use static badges or none.

For the **Sponsor** button at the top of the repo, add `.github/FUNDING.yml` together with the Ko-fi badge:

```yaml
ko_fi: aldirafa
```

A README that is also the package README on nuget.org needs absolute URLs for images and links. nuget.org shows images only from hosts it trusts and no SVG from the repo itself, so give the package its own short `docs/nuget-readme.md` instead.
