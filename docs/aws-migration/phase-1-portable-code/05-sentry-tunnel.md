# P1-05: Own route for the Sentry tunnel

**Tag:** `AWS-P1-05` · **Owner:** Claude · **Effort:** S

## TL;DR

`tunnelRoute: "/monitoring"` generates rewrites to `*.ingest.sentry.io` with `has` conditions.
Amplify fails the build on a `has` it cannot apply. Replace them with our own route handler at the
same path.

## Context

- `next.config.mjs:164`: `tunnelRoute`.
- `src/middleware.ts`: the matcher already skips `/monitoring`, so keep that path.
- The CSP has no Sentry origin in `connect-src` (`next.config.mjs:88`), so without a tunnel the
  browser's events are blocked.
- Installed: `@sentry/nextjs` 10.53.1. Sentry's built-in tunnel (`serveTunnelIntegration`) needs
  11.13, and a major upgrade is not part of this migration.

## Files affected

| File | Change |
|---|---|
| `next.config.mjs` | Remove `tunnelRoute` |
| `src/instrumentation-client.ts` | `tunnel: "/monitoring"` |
| `src/app/monitoring/route.ts` (new) | `POST`: parse the first line of the envelope, accept it only if its DSN is ours, forward the raw body to `https://<host>/api/<project>/envelope/`, answer with Sentry's status |
| `src/app/monitoring/__tests__/route.test.ts` (new) | Accepted, wrong DSN, malformed, too large, Sentry down |

## Acceptance criteria

- The routes manifest of the build has no rewrite to `sentry.io`.
- An envelope for another host or project gets 400 and nothing is sent. The destination is built
  from **our** DSN, never from the request.
- The body is capped (1 MB) and passed on as bytes; it can be compressed or hold binary items.
- No cookie or `Authorization` header is forwarded. The visitor's IP is, through `getClientIp`,
  if today's tunnel does so.
- A browser error on staging reaches Sentry through `/monitoring`.

## Test plan

`pnpm test`, `pnpm lint`, `pnpm build`; then a test error on staging (Vercel).

## Gotchas

- Keep it cheap: it runs once per event and spends compute. If Sentry fails, answer and move on,
  with no retry and no error thrown (it would report itself).
- `isValidOrigin()` rejects a request without `Origin`; check what `sendBeacon` and keep-alive
  requests send before adding it here.
- On our own domain the path must stay out of the `[locale]` routes: a static segment wins, but
  confirm with `curl -X POST /monitoring`.

## Out of scope

Upgrading Sentry to 11.
