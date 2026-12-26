# P2-04: Validate every feature

**Tag:** `AWS-P2-04` · **Owner:** Both · **Effort:** L (can take several sessions; tick as you go)

## TL;DR

Go through what the site does, on `https://aws.gustavoai.dev`, and compare with Vercel's staging
when in doubt. Then run the e2e suite against it.

## Platform

- [ ] `/` answers 200 in Spanish without cookies, whatever the `Accept-Language`; `/en` in English
- [ ] With a session, a typed `/` goes to the landing decision; in-app «Inicio» shows the home
- [ ] A signed-out visitor never receives the redirect of a signed-in one from the cache
- [ ] A price edited at `/admin/pricing` shows on `/` and `/mentoria`, in both languages, within
      seconds. Same for the schedule, and for `GET /api/pricing` and `/api/schedule`
- [ ] It still shows after the next deployment, and after a rollback (see Gotchas)
- [ ] Lessons and posts come from the cache; note the header that proves it
- [ ] `/sesion/*` has exactly its own `Permissions-Policy`, COOP and COEP; the other pages have the
      global ones; the CSP is identical to Vercel's
- [ ] `/blog/<slug>/ejemplos/*` is `text/plain`; Google avatars load through `next/image`
- [ ] 404, `robots.txt`, `sitemap.xml`, `site.webmanifest`

## Business

- [ ] Google sign-in (popup and redirect), sign-out
- [ ] Free call: book, email in both languages, calendar event, reschedule, cancel
- [ ] Paid class with a test card: webhook, booking, email. Also a 3DS card and a declined one
- [ ] Pack: buy, book with a credit, cancel, credit returned
- [ ] Checkout twice in a row: one charge
- [ ] Classroom: closed before its time, then video and audio both ways, chat, end
- [ ] Assistant: answer, slot chips, free call proposal, a reply that takes more than 10 s
- [ ] Course progress, lesson search, votes and error reports
- [ ] Python cells run
- [ ] Admin: users, students, courses, feedback, credit adjustment
- [ ] The three internal cron routes: 401 without the secret, 200 with it
- [ ] Mobile app (development build with `EXPO_PUBLIC_API_BASE` on the pilot): sign-in, book,
      cancel. Read `CLAUDE.md` of that repository first; no publishing

## Operation

- [ ] A browser error and a server error reach Sentry with release and `preview`
- [ ] `aws amplifygen3 logs get --env preview --since 1h` shows our structured logs, no secrets
- [ ] Google Calendar still answers after 24 h (token renewal on Node 24)
- [ ] Response times of `/`, a lesson, `/api/availability` and `/api/book`, cold and warm, against
      Vercel's staging. The test database is in `eu-north-1`, so production will differ
- [ ] `aws amplifygen3 rollback` works on `preview`

## The e2e suite

`.github/workflows/e2e.yml` starts on Vercel's `deployment_status`. Amplify posts to pull requests,
and nothing in its docs says it emits that event.

1. Add `workflow_dispatch` with a `base_url` input, next to the current trigger, and use it for
   `E2E_BASE_URL`. Move its Node to 24 only if P1-06 proved Google works there.
2. Run it against the pilot. It resets the test database: ask first, and do not run it at the same
   time as Vercel's run.

## Gotchas

- Mark a failure as a migration problem only after repeating it on Vercel's staging. The suite is
  timing-sensitive: a single failure needs a second run.
- The cache belongs to a deployment. After a **rollback**, the older deployment may show the
  prices and schedule it was built with. The charge is always read live, so what matters is a
  shown price that differs from the charge. If it happens, add to the rollback runbook:
  "save prices and schedule once from the admin panel".
- `revalidateTag(tag, "max")` serves the old value once while it refreshes. Reload twice.
