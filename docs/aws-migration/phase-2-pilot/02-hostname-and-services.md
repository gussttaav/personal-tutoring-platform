# P2-02: Hostname and external services

**Tag:** `AWS-P2-02` · **Owner:** Gustavo; Claude verifies · **Effort:** S

## TL;DR

Give the pilot its own hostname and register it in Google and Stripe (test mode). Do not reuse
`staging.gustavoai.dev`: the development build of the mobile app points at it.

## Steps

1. **Domain:** `aws amplifygen3 domain add aws.gustavoai.dev --env preview --dns-type manual`. Add
   the records it prints in Cloudflare as **DNS only** (grey cloud). Follow with
   `aws amplifygen3 domain verify aws.gustavoai.dev --watch --timeout 30m`. Note how long it takes.
2. **Google Cloud**, OAuth web client used by staging: add `https://aws.gustavoai.dev` as an
   origin and `https://aws.gustavoai.dev/api/auth/callback/google` as a redirect URI. The chat's
   calendar comparison uses `NEXT_PUBLIC_GOOGLE_CLIENT_ID`: add the origin there if it is another
   client.
3. **Stripe, test mode:** point the existing staging webhook at
   `https://aws.gustavoai.dev/api/stripe/webhook`. Its signing secret does not change.

## Acceptance criteria

- `https://aws.gustavoai.dev` answers with a valid certificate.
- Google sign-in works there, popup included.
- A test event sent from Stripe gets a 200.

## Gotchas

- **Do not add a second Stripe endpoint next to Vercel's.** Both hosts share the test database;
  the same event handled twice at once could make one of them see the slot taken by the other and
  refund the payment. Production does not have this problem: one endpoint, one hostname.
- While the endpoint points at Amplify, paid bookings on Vercel's staging stay unconfirmed. Put it
  back if the pilot stops.
- If a CAA record is ever added to the domain, it must allow `amazon.com`.
- The pilot is public and `robots.ts` lets it be crawled, as on staging today. If it will stay up
  for weeks, check that it does not appear in search results.
