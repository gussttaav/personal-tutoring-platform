# P3-04: Switch gustavoai.dev

**Tag:** `AWS-P3-04` · **Owner:** Gustavo changes DNS; Claude watches and checks · **Effort:** M

## TL;DR

Change the DNS records of `www` and of the root domain in Cloudflare, following the corrected
rehearsal. Going back is restoring two records.

## Context (2026-12-26; read them again on the day)

| Hostname | Today | After |
|---|---|---|
| `www.gustavoai.dev` | Serves; CNAME `7d03f11631045cff.vercel-dns-017.com` | `production` |
| `gustavoai.dev` | 307 → `www` (resolves to `216.198.79.1`) | Redirect to `www` with **307** |

Stripe, cron-job.org, Google and the mobile app do not change: same hostnames.

## Before

- [ ] P3-02 and P3-03 done. The same commit is live on both hosts
- [ ] The day before: TTL 60 s, current records written in STATUS
- [ ] No class within the next 3 hours, and low-traffic time
- [ ] No cron job due in that hour
- [ ] Nobody edits prices or schedule from now until the end: each host has its own cache
- [ ] Prices and schedule shown on the Amplify URL match the admin panel

## Switch

1. `domain add www.gustavoai.dev --env production --dns-type manual`: certificate and ownership
   records first.
2. Start the loop of the rehearsal.
3. Change the CNAME of `www`. Wait for `active`.
4. Add the root domain:
   `aws amplifygen3 domain add gustavoai.dev --redirect-to www.gustavoai.dev --status-code 307`.
   Its target must already be active. Change its record (Cloudflare flattens a CNAME at the root).

## Right after

- [ ] `www` and root, from two networks: Amplify answers, valid certificate, path kept
- [ ] Sign-in; a free call booked, received by email and cancelled
- [ ] The **published** mobile app: sign-in and personal area
- [ ] Stripe: resend a recent, already handled event → 200 and nothing duplicated
- [ ] Cron jobs: next run 200
- [ ] Classroom with a test booking: video and audio
- [ ] Save prices and schedule once from the admin panel, and see them on the site
- [ ] Sentry and `logs get --env production` quiet
- [ ] Search Console: no new errors in the following days

## Going back

Restore the two records written down. With the TTL at 60 s it takes minutes. Nothing has to be
undone in data: both hosts use the same database, Redis and Stripe account.

Go back **without debugging first** if sign-in, booking, payment or the classroom fails and the
cause is not clear in 15 minutes.

For a bad deployment with a healthy host, use `aws amplifygen3 rollback --env production` instead
(seconds), and then save prices and schedule from the admin panel.

## Gotchas

- During propagation both hosts serve. An event redelivered to the other host is safe: handling
  is idempotent in the database.
- Keep 307, not 301: a 301 is cached by browsers for a long time and may turn a `POST` into a
  `GET`.
- Restore the original TTLs in P4-01, not today.
