# P3-01: Privacy policy and analytics

**Tag:** `AWS-P3-01` · **Owner:** Claude; Gustavo decides Q1 and approves the text · **Effort:** M

## TL;DR

The policy names Vercel as host and as visit statistics. Both change with the switch. Update the
text and replace, or drop, what Vercel Analytics gives today.

## Context

- `src/components/policy/PolicyContent.tsx:91` (es) and `:309` (en): the Vercel entry.
- `src/app/[locale]/layout.tsx:4`: `<Analytics />`.
- `src/lib/booking-analytics.ts` (`intro_call_booked`, `class_booked`): Supabase already holds the
  truth in `users.first_booking_*` and `utm_*`. Losing these events loses no data.
- `src/lib/chat-analytics.ts` (`chat_message_sent`, `chat_voice_*`): **only** in Vercel. The
  decision on `CHAT-AGENT-P2-03` was to be taken with four weeks of these numbers.

## Decision needed (Q1)

| Option | Page views | Our events | Notes |
|---|---|---|---|
| **A (default)** | Cloudflare Web Analytics | Dropped | Free; no cookies according to Cloudflare. Needs its script and endpoint in the CSP, and an entry in the policy |
| B | None | Dropped | Least work |
| C | As A | A small daily-counter table in Supabase | Only if the voice numbers are still wanted |

Before choosing, export what Vercel Analytics holds: it goes away with the project.

## The change

1. Policy, both languages: hosting by Amazon Web Services (Amplify, Ireland, with a worldwide
   content network) and its privacy link; statistics as decided. During Phase 3 **both hosts are
   named**, because the rollback is Vercel; P4-02 removes Vercel. Update the policy's date.
2. The analytics option chosen, loaded only in production.
3. Leave `track()` calls in place while Vercel is the rollback, unless option C replaces them.

## Acceptance criteria

- Every service that receives visitor data is in the policy, in both languages.
- Nothing is stored on the visitor's device for measurement: the site has no consent banner
  (`ATTRIBUTION-MEMORY-01`).
- No CSP errors in the console on `/`, a lesson and `/sesion/*`.

## Test plan

`pnpm test`, `pnpm lint`, `pnpm check:messages`, `pnpm build`, then a look at `/privacidad` in both
languages and at the footer's policy modal.

## Gotchas

- Confirm with the provider's current documentation what it stores and sends before writing it in
  the policy. The text is a statement to users, not a guess.
- `<Analytics />` on Amplify would request a path that does not exist there. Render it only when
  the host is Vercel.
