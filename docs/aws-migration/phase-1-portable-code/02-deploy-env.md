# P1-02: Host-neutral environment and commit

**Tag:** `AWS-P1-02` · **Owner:** Claude · **Effort:** S

## TL;DR

`VERCEL_ENV` and `VERCEL_GIT_COMMIT_SHA` do not exist on Amplify. Read `APP_ENV` and an inlined
commit SHA first, and fall back to the Vercel ones.

## Context

- `src/lib/startup-checks.ts:114-118`: with `VERCEL_ENV` absent and `NODE_ENV=production`, the
  deployment counts as production and `E2E_MODE=true` **throws at startup**. Staging on Amplify
  would not start.
- `sentry.server.config.ts:10-11`, `sentry.edge.config.ts:11-12`,
  `src/instrumentation-client.ts:16-17`: release and environment.
- `next.config.mjs:15-18`: inlines both for the browser.
- Amplify's docs list no variable with the commit SHA.

## Files affected

| File | Change |
|---|---|
| `src/lib/deploy-env.ts` (new) | `getDeployEnv(): "production" \| "preview" \| undefined` = `APP_ENV`, else `VERCEL_ENV` |
| `src/lib/startup-checks.ts` | `isProdDeploy` uses it. Neither set and `NODE_ENV=production` is still production. An `APP_ENV` with any other value throws |
| `next.config.mjs` | Inline `NEXT_PUBLIC_APP_ENV` and `NEXT_PUBLIC_APP_COMMIT_SHA` (`APP_COMMIT_SHA` → `VERCEL_GIT_COMMIT_SHA` → `git rev-parse HEAD` in a try/catch → undefined). Pass the SHA to `withSentryConfig` as `release.name` when there is one |
| The three Sentry configs | Read the two inlined variables |
| `src/lib/__tests__/startup-checks.test.ts` (new) | The table below |

| `APP_ENV` | `VERCEL_ENV` | `NODE_ENV` | `E2E_MODE=true` |
|---|---|---|---|
| `preview` | – | production | starts |
| `production` | – | production | throws |
| – | `preview` | production | starts |
| – | `production` | production | throws |
| – | – | production | throws |
| `production` | `preview` | production | throws |

## Acceptance criteria

- The table passes. With no `APP_*` variable, Vercel behaves as today.
- Browser and server events of one deployment carry the same `release` and `environment`.

## Test plan

`pnpm test:unit`, `pnpm lint`, `pnpm build`.

## Gotchas

- `/api/test/auth` signs a session for a whitelisted email with no password. The guard is what
  keeps it out of production, so the unknown case must stay closed.
- Read the inlined names literally (`process.env.NEXT_PUBLIC_APP_ENV`); a computed key is not
  replaced at build time.

## Out of scope

Removing the `VERCEL_*` fallbacks (P4-02).
