# P1-04: One trusted client IP

**Tag:** `AWS-P1-04` · **Owner:** Claude · **Effort:** S

## TL;DR

Rate limits key on the **first** value of `X-Forwarded-For`. Vercel overwrites that header, so it
is safe there. A proxy that appends instead leaves the first value in the visitor's hands. Make
the position configurable, and use one helper everywhere.

## Context

- `src/lib/ip-utils.ts:18-29`: `getClientIp()`, used by 14 files.
- `src/app/api/chat-session/route.ts:50` repeats the logic by hand.
- Amplify's docs do not say which header carries the client IP, or how many hops it adds. P2-03
  measures it; this task makes the answer a setting.

## Files affected

| File | Change |
|---|---|
| `src/lib/ip-utils.ts` | `TRUSTED_PROXY_HOPS`: unset = today's behaviour; `n` ≥ 1 = the n-th value **from the right**. Fewer values than `n`, or not an IP: `"unknown"`. With it set, `x-real-ip` is ignored |
| `src/app/api/chat-session/route.ts` | Uses `getClientIp` |
| `src/app/api/test/client-ip/route.ts` (new) | Only with `E2E_MODE=true` (404 otherwise, like `/api/test/auth`): returns the IP-related request headers and what `getClientIp` answers |
| `src/lib/__tests__/ip-utils.test.ts` (new) | See below |

## Acceptance criteria

- Hops unset: same result as today for a single value, a list, `x-real-ip` and nothing.
- Hops = 1: `"6.6.6.6, 203.0.113.7"` → `203.0.113.7`. Hops = 2: `"6.6.6.6, 203.0.113.7, 10.0.0.1"`
  → `203.0.113.7`. Forged values on the left never change the result.
- IPv6 is accepted.
- No `x-forwarded-for` read is left in `src/` outside the helper and the test route.

## Test plan

`pnpm test`, `pnpm lint`. The existing tests that set `x-forwarded-for` pass unchanged.

## Gotchas

- `"unknown"` is one bucket shared by everyone, so a wrong value of the setting blocks real
  visitors quickly. That is the safe direction, and P2-03 must catch it.
- The test route must return only the headers it needs, never cookies or `Authorization`.

## Out of scope

Changing limits or limiter keys.
