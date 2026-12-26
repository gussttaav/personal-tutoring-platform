# Phase 1: portable code

**Outcome:** one commit runs unchanged on Vercel and on Amplify. Nothing here changes what a
visitor sees, and Vercel stays the only host.

| Task | What |
|---|---|
| [P1-01](01-single-instrumentation.md) | One `instrumentation.ts`, so server-side Sentry starts |
| [P1-02](02-deploy-env.md) | `APP_ENV` and the commit SHA stop depending on `VERCEL_*` |
| [P1-03](03-private-key-parameter-store.md) | The Google private key can come from Parameter Store |
| [P1-04](04-client-ip.md) | One client-IP helper that can trust a proxy chain other than Vercel's |
| [P1-05](05-sentry-tunnel.md) | `/monitoring` is our route, not a rewrite |
| [P1-06](06-node-pnpm-amplify-build.md) | Node 24, pnpm 11, `amplify.jsonc` |

Order: 01 → 02 → the rest in any order, 06 last.

**Exit criteria**
- [ ] `pnpm test`, `pnpm lint`, `pnpm build` green
- [ ] `npx @aws-amplifygen3/adapter-nextjs` builds locally with Node 24
- [ ] Deployed to staging **on Vercel**: sign-in, a free booking, a price edit and a Sentry test
      event (browser and server) work as before
- [ ] No Vercel behaviour lost: with none of the new variables set, the code acts as today
