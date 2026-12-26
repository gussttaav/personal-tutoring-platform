# P1-06: Node 24, pnpm 11 and the Amplify build

**Tag:** `AWS-P1-06` · **Owner:** Claude · **Effort:** M

## TL;DR

Amplify builds and runs on Node.js 24 and installs with the latest pnpm. Make the repository work
with both, add `amplify.jsonc`, and prove the Amplify build locally.

## Context

- `package.json`: `engines.node` is `22.x`; `packageManager` is pnpm 10.33.4; the packages allowed
  to run install scripts are in `pnpm.onlyBuiltDependencies`, which **pnpm 11 ignores** (it wants
  `allowBuilds` in `pnpm-workspace.yaml`, which does not exist).
- `ci.yml` uses Node 22. `e2e.yml` pins 22.22.3 because undici in 22.23.0 broke Google's OAuth
  token request with `ERR_STREAM_PREMATURE_CLOSE`. **Node 24 may have the same problem**, and that
  would stop bookings.
- Local: nvm has 24.16.0.

## Do this first

With Node 24, call Google Calendar's free/busy through `CalendarClient` against the **test**
calendar, several times. If it fails, stop: find a fix (another undici, or a different transport
for `gaxios`) before anything else, because the runtime version cannot be chosen on Amplify.

## Files affected

| File | Change |
|---|---|
| `package.json` | `engines.node` accepts 22 and 24 |
| `pnpm-workspace.yaml` (new) | `allowBuilds` for `@sentry/cli` and `unrs-resolver`. Keep the old field while pnpm 10 is pinned |
| `amplify.jsonc` (new) | Below |
| `.gitignore`, `eslint.config.mjs` | Ignore `.amplify` |
| `.github/workflows/ci.yml` | Node 24 |

```jsonc
{
  "name": "gustavoai",
  "deploy": {
    "install": "pnpm install --frozen-lockfile",
    "build": "npx @aws-amplifygen3/adapter-nextjs",
    "output_directory": ".amplify"
  },
  "env": { "production": {}, "preview": {} }
}
```

## Acceptance criteria

- `pnpm install --frozen-lockfile` works from scratch with pnpm 10.33.4 and with the latest one,
  with no `ERR_PNPM_IGNORED_BUILDS`.
- The adapter builds with Node 24. Record in STATUS: time, warnings, size and number of files in
  `.amplify`.
- In its output, `/sesion/*` carries the three headers of its own rule, and `/blog/*/ejemplos/*`
  is `text/plain`.
- `pnpm test`, `pnpm lint`, `pnpm build` on Node 24.

## Gotchas

- Vercel reads `engines` too and may move to Node 24 with this change. Look at the staging build
  log, and test a booking there before it reaches `main`.
- `aws amplifygen3 create` rewrites `amplify.jsonc` and drops comments. Compare after P2-01.
- Leave `cache_key` unset: by default cookies are not part of the cache key, which is what the
  static pages want.
- Do not run the adapter while `pnpm dev` is using `.next`.

## Out of scope

The e2e workflow's Node version and trigger (P2-04). Moving the pinned pnpm to 11.
