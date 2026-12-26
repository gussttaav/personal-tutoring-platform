# P1-01: One instrumentation hook

**Tag:** `AWS-P1-01` · **Owner:** Claude · **Effort:** S

## TL;DR

There are two hooks, `instrumentation.ts` (root) and `src/instrumentation.ts`. The build compiled
only the root one. Merge them into `src/instrumentation.ts` and delete the other.

## Context

- Root `instrumentation.ts`: calls `validateEnv()` (`src/lib/startup-checks.ts`).
- `src/instrumentation.ts`: loads `sentry.server.config` / `sentry.edge.config`, runs
  `userService.bootstrapAdminsFromEnv()`, exports `onRequestError`.
- Evidence, in the `.next` of 2026-12-06: `server/instrumentation.js` loads one chunk whose source
  map lists only `../../../instrumentation.ts`, and no server chunk contains the text of
  `sentry.server.config.ts`. So in that build server errors did not reach Sentry through this
  path. It was not checked in the Sentry project itself.
- It matters now: the pilot needs server errors to be visible.

## Files affected

| File | Change |
|---|---|
| `instrumentation.ts` | Deleted |
| `src/instrumentation.ts` | On `nodejs`: `validateEnv()` first, then Sentry, then the admin bootstrap. Edge branch and `onRequestError` unchanged |

## Acceptance criteria

- After `pnpm build`, the source map of the chunk in `.next/server/instrumentation.js` lists
  `src/instrumentation.ts`, and a server chunk contains `[redacted-email]`.
- Starting without a required variable still fails with the `[startup]` message.
- A forced server error on staging appears in Sentry.

## Test plan

- `pnpm test`, `pnpm lint`, `pnpm build`, the two checks above.
- `pnpm start` with a complete `.env`: starts, home answers 200.

## Gotchas

- `bootstrapAdminsFromEnv()` starts running again on every cold start, before the first request:
  one role read in Supabase per address in `ADMIN_EMAILS`. It catches its own errors
  (`src/services/UserService.ts:57-82`), so a Supabase failure does not stop the server.
- Server-side Sentry adds weight and tracing (`tracesSampleRate` 0.1). Compare the cold start on
  staging before and after.
- This may surface errors that were always there. Triage them apart from this task.

## Out of scope

Changing the Sentry options or the list in `startup-checks.ts`.
