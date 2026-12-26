# P4-02: Remove Vercel

**Tag:** `AWS-P4-02` · **Owner:** Claude (code, docs), Gustavo (accounts) · **Effort:** M

## TL;DR

Take Vercel out of the code, then the docs, then the account. After the last step there is no
quick way back.

## Code

| File | Change |
|---|---|
| `package.json` | Remove `@vercel/analytics` and `@vercel/functions` (the second is not imported anywhere today) |
| `src/app/[locale]/layout.tsx`, `src/lib/booking-analytics.ts`, `src/lib/chat-analytics.ts` | According to Q1 (P3-01), with their callers and tests |
| `next.config.mjs` | CSP without `va.vercel-scripts.com` and `vercel.live`; no `VERCEL_*`; no `automaticVercelMonitors` |
| `src/lib/deploy-env.ts`, `src/lib/startup-checks.ts` | `APP_ENV` only, and required in production; the error text names Amplify |
| `src/lib/ip-utils.ts` | `TRUSTED_PROXY_HOPS` required in production; comments |
| `src/components/policy/PolicyContent.tsx` | Without Vercel, in both languages |
| `.github/workflows/e2e.yml` | Without `deployment_status`. New trigger for `staging`: the manual one, or a job that waits until the site serves the commit just pushed. Its header comment too |
| `CLAUDE.md`, `README.md`, `.env.example` | Hosting, limits (60 s, 4 KB, Node 24), cron note, how to deploy and roll back, where the private key lives |

## Accounts (Gustavo, last)

1. Confirm that analytics and logs worth keeping were exported.
2. Remove the domains from the Vercel project and disconnect Git. Wait a few days.
3. Delete the project. **It is permanent.**
4. Remove Vercel's leftover records in Cloudflare and its redirect URIs in Google.
5. Rotate the secrets that were stored in Vercel, one at a time, checking the site after each.

## Acceptance criteria

- `pnpm test`, `pnpm lint`, `pnpm build` and the e2e suite green.
- The exit criteria in the [phase README](README.md).

## Gotchas

- Rotating `AUTH_SECRET` signs everyone out, and `CANCEL_SECRET` breaks the cancellation links
  already sent by email. Decide if they are worth it.
- The Google key is a new key of the service account: update Parameter Store **and** the GitHub
  secret, then delete the old one.
- Ask before merging: the code changes make the Vercel rollback useless.
