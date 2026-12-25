# .NET

Aldi's best recent example is `aldirafa/Sunda.NET`.

## Package metadata

In the library's project file: `PackageId`, `Version`, `Authors`, `Description`, `PackageTags`, `PackageLicenseExpression`, `PackageReadmeFile` (with the matching `<None Include="..." Pack="true" PackagePath="\" />`), `PackageProjectUrl`, `RepositoryUrl`, `RepositoryType`, `GenerateDocumentationFile`, `IncludeSymbols` with `SymbolPackageFormat` `snupkg`. Don't change the `PackageId` of a published package: that makes a new package.

The version comes from the tag; the release workflow overrides the one in the project file. Tag `v1.2.3` publishes `1.2.3`, `v1.2.3-beta.1` a prerelease.

Placeholders: `__SOLUTION__` (the `.slnx` or `.sln`), `__PROJECT__` (the library's project file), `__PACKAGE__` (the `PackageId`). Use `windows-latest` for projects that target `net*-windows`. If the existing code has warnings, leave out `-warnaserror`. Repos with live API tests need the same test filter in CI and release.

Test the pack locally: `dotnet pack __PROJECT__ -c Release -o <temp folder>`, then list the `.nupkg` (it is a zip) and check the README, licence and that nothing private is inside.

## Trusted Publishing, once per package

The GitHub account is `aldirafa`; the nuget.org account is `oichidan`. The `user:` of `NuGet/login` is always `oichidan`. No API key is stored.

At nuget.org, signed in as `oichidan`: account name > **Trusted Publishing** > add a policy.

| Field | Value |
|---|---|
| Package Owner | `oichidan` |
| Repository Owner | `aldirafa` |
| Repository | the repo name |
| Workflow File | `release.yml` (file name only) |
| Environment | empty, unless the job has `environment:` |

Renaming the workflow file breaks an existing policy. In an old repo keep its name (`publish.yml`, `publish-nuget.yml`, ...) unless Aldi agrees to update the policy too.

## Release command to hand over

```bash
git tag v0.1.0
```

```bash
git push origin v0.1.0
```
