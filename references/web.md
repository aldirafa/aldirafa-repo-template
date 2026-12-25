# Next.js on Vercel, and Tauri

Package manager is bun; commit `bun.lock`. Use the scripts that `package.json` has. The usual set is `lint`, `typecheck`, `test`, `build`; propose a missing one, don't invent a CI step for it. `bun run test` runs the script, `bun test` runs Bun's own runner: pick what the project uses.

## Next.js on Vercel

- No deploy workflow. Vercel's GitHub integration deploys `main` and gives every pull request a preview. CI only checks.
- `typecheck` should be `next typegen && tsc --noEmit`. Plain `tsc` passes on a machine that has built before and fails in CI, because types such as `LayoutProps` are generated. Test it with `.next` and `next-env.d.ts` deleted.
- If tests need Postgres, keep the `services` block and name the variable the tests read; otherwise delete it.
- Every variable the code reads belongs in `.env.example` with an empty or harmless value. If the build needs one, put a dummy value in the CI step, never a real one.
- `homepage` is the Vercel URL. Look it up; don't guess it.
- Prisma and Drizzle need their generate step before `typecheck` and `build`, if no script does it already.

## Tauri

- Three version numbers must match: `package.json`, `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml`. The release workflow checks them against the tag. If `tauri.conf.json` reads its version from `package.json`, adapt the check.
- The release is a draft, so Aldi can look at the installers before publishing.
- `__APP__` is the app's display name.
- The installers are not code-signed. Say so in the README and explain in the wiki how to open the app on Windows and macOS.
- Some apps need more Linux packages; copy what the project's own build docs list.
