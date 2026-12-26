# P2-03: Measure and set the client IP

**Tag:** `AWS-P2-03` · **Owner:** Both · **Effort:** S

## TL;DR

Find out what `X-Forwarded-For` looks like on Amplify and set `TRUSTED_PROXY_HOPS` (P1-04), so a
forged header cannot dodge a rate limit.

## Steps

1. Call `https://aws.gustavoai.dev/api/test/client-ip`:
   - as is, from the home connection and from a phone on mobile data;
   - with `-H 'X-Forwarded-For: 6.6.6.6'`, and with a list of two;
   - over IPv6, if there is a connection;
   - with a forged `X-Real-IP`.
2. Find the position, **from the right**, where the real public IP always is. If a dedicated header
   exists that a visitor cannot set, prefer it: that needs a small change to the helper.
3. Set `TRUSTED_PROXY_HOPS` in `preview` and redeploy.
4. Repeat step 1, then go past the limit of a public route twice: with a fixed forged header and
   with a different one per request.

## Acceptance criteria

- The helper returns the real IP in every case of step 1.
- Changing the forged header does not avoid the 429.
- Two different connections do not share a bucket.
- The value and the raw evidence (with the personal IPs masked) are in STATUS.

## Gotchas

- Measure on the custom hostname **and** on the `amplify.app` URL: the chain may differ, and both
  are reachable by anyone.
- If the position is not stable, it is a **no-go**. The alternative, Cloudflare's proxy in front
  with `CF-Connecting-IP`, is only safe if the Amplify URL cannot be reached directly.
- The limiters share the test Redis with Vercel's staging.
