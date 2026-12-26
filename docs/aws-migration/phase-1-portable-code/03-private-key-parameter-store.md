# P1-03: Google private key from Parameter Store

**Tag:** `AWS-P1-03` · **Owner:** Claude · **Effort:** M

## TL;DR

The variables do not fit in Amplify's 4 KB with `GOOGLE_PRIVATE_KEY` among them. Read the key from
the environment when it is there (Vercel, local, CI) and otherwise from an SSM Parameter Store
`SecureString` named by `GOOGLE_PRIVATE_KEY_PARAMETER`.

## Context

- Estimated size of the production variables as JSON: ~4.4 KB in use, ~2.6 KB without the key.
  Dropping only the Sentry token leaves ~4.15 KB: still over.
- Only runtime reader: `src/infrastructure/google/CalendarClient.ts:30-40` (`getCalendar()`,
  synchronous, memoised). `e2e/global-setup.ts` and `e2e/fixtures/cleanup.ts` read the variable
  from GitHub secrets and do not change.
- `src/lib/startup-checks.ts:28,83-97` requires the variable and checks its PEM header.
- On Amplify the SDK takes the environment role's credentials by itself. No access keys.

## Files affected

| File | Change |
|---|---|
| `src/infrastructure/google/private-key.ts` (new) | `getGooglePrivateKey(): Promise<string>`: env first, else `GetParameter` with decryption. Memoised per process; a failure is **not** memoised. `import()` the SDK only on the SSM path |
| `src/infrastructure/google/CalendarClient.ts` | `getCalendar()` becomes async and memoises the **promise**; its three callers await it; a rejected promise is cleared |
| `src/lib/startup-checks.ts` | Requires `GOOGLE_PRIVATE_KEY` **or** `GOOGLE_PRIVATE_KEY_PARAMETER`; PEM check only on the first. No network call at startup |
| `package.json` | `@aws-sdk/client-ssm` |
| Tests | `private-key.test.ts` (new), `CalendarClient.test.ts`, `startup-checks.test.ts` |

## Acceptance criteria

- With `GOOGLE_PRIVATE_KEY` set, the AWS SDK is never imported.
- Two concurrent first calls make one `GetParameter`. After a failed call the next one retries.
- `\\n` is turned into `\n` and the PEM header checked on both paths. No log line or error
  carries the key.
- With neither variable, startup fails naming both.

## Test plan

- Unit tests with the SSM client mocked. `pnpm test`, `pnpm lint`, `pnpm build`.
- On staging (Vercel): the booking calendar still shows slots.

## Gotchas

- `__resetCalendarClient()` must reset the key too, or tests leak into each other.
- Set a short timeout and few retries on the SSM client: a booking waits for it on a cold start.
- Check that the server trace does not grow noticeably (`REFACTOR-R4-P2-01` removed a 10 MB
  Google chunk from almost every API route).

## Out of scope

Creating the parameter and the role (P2-01). Moving other secrets: they fit.
