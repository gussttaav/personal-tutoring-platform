# P3-02: Deploy production without the domain

**Tag:** `AWS-P3-02` · **Owner:** Gustavo runs; Claude prepares and verifies · **Effort:** M

## TL;DR

Move the AWS account to its paid plan, load the production variables and deploy `main` to
`production`. Visitors still use Vercel; this deployment is checked **read-only**.

## Steps

1. **AWS account plan:** upgrade to the paid plan. Otherwise the account, and the site with it,
   closes on 2027-04-11 or when the credits run out. The remaining credits carry over. Adjust the
   budgets: the zero-spend one will now warn about cents of logs.
2. Re-read the Amplify quota and pricing pages.
3. **Merge** `staging` into `main` with Phase 1 and P3-01, and let Vercel deploy it. Give it a few
   days as the live site **before** moving the host, so that a failure has one possible cause.
4. **Parameter and role** of `production`, as in P2-01 but separate: other parameter, other role,
   `full` mode, log retention.
5. **Variables:** the production ones, with `APP_ENV=production`, `AUTH_TRUST_HOST=true`,
   `GOOGLE_PRIVATE_KEY_PARAMETER`, `TRUSTED_PROXY_HOPS` as measured, and
   `NEXT_PUBLIC_BASE_URL` **exactly as on Vercel**. Never `E2E_MODE` or `E2E_EMAILS`.
6. **Deploy** `main` by hand: `aws amplifygen3 deploy --env production --logs`.
7. Turn on automatic deployments from `main`, with pull requests off:
   `aws amplifygen3 env edit --env production --git-branch main --deploy-on-push enable --deploy-on-pull-request disable --deploy-on-fork-pull-request disable`.

## Acceptance criteria (on the `amplify.app` URL)

- [ ] `/`, `/en`, `/mentoria`, a lesson, a post, `sitemap.xml`: 200, with real prices
- [ ] `/api/availability` for a working day matches production on Vercel
- [ ] `/api/test/auth` and `/api/test/client-ip` answer 404
- [ ] Cron routes without the secret: 401
- [ ] Names in `var list` match Vercel's, minus the ones removed on purpose
- [ ] A server log line arrives in CloudWatch, and Sentry shows `production`

## Gotchas

- **It is connected to the real database, calendar, Stripe and email.** Only read. Do not call the
  cron routes with the secret: they act on real bookings.
- Sign-in and every `POST` fail on this URL on purpose: the CSRF check and Google's redirect use
  the base URL. That is not a fault.
- The Amplify URL stays public after the switch. Check that its pages declare
  `www.gustavoai.dev` as canonical, so it does not compete in search results.
- From here on, each push to `main` builds twice, once per host.
