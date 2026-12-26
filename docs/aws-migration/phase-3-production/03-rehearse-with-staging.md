# P3-03: Rehearse the switch with staging

**Tag:** `AWS-P3-03` · **Owner:** Gustavo changes DNS; Claude measures · **Effort:** S

## TL;DR

Move `staging.gustavoai.dev` from Vercel to Amplify exactly as production will move, timing the
outage, and undo it once. It has the same starting point: a hostname in use on Vercel, with DNS in
Cloudflare.

## Context (2026-12-26)

| Hostname | Today | After |
|---|---|---|
| `staging.gustavoai.dev` | Serves; CNAME `7d03f11631045cff.vercel-dns-017.com` | `preview` on Amplify |
| `www.staging.gustavoai.dev` | 307 → `staging.gustavoai.dev` | Same, with `--redirect-to` and `--status-code 307` |

## Steps

1. A day before: TTL of both records at 60 s. **Write down the current records.**
2. `domain add staging.gustavoai.dev --env preview --dns-type manual`. Add first the certificate
   and ownership records only. Check whether the certificate is issued **while Vercel still
   serves**: that decides how short the outage can be.
3. Start a loop that calls the hostname every 2 s, noting the time, status and serving host.
4. Change the routing record. Wait for `domain verify --watch`.
5. Add `www.staging` as a redirect. Check that it keeps the path and the query.
6. **Go back** to Vercel's records, confirm it serves with a valid certificate, and time it. Then
   move to Amplify again for good.
7. Set `NEXT_PUBLIC_BASE_URL` to `https://staging.gustavoai.dev` and redeploy. Point the Stripe
   test webhook back to it. Remove `aws.gustavoai.dev` from Amplify, Cloudflare and Google.
8. Run the e2e suite against `staging.gustavoai.dev` and update the `E2E_BASE_URL` secret if
   needed.

## Acceptance criteria

- Times in STATUS: certificate, outage going, outage coming back.
- Sign-in, a booking and the development build of the mobile app work on the hostname.
- The production runbook (P3-04) is corrected with what was learnt.

## Gotchas

- Do not remove the domain from the Vercel project. If its certificate lapses with the DNS
  elsewhere, going back takes longer: check it at each step.
- Records in Cloudflare stay as DNS only.
- If the outage is more than a few minutes, find out why before touching production.
