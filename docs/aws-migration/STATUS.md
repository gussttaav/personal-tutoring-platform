# Migration to AWS Amplify: status

**Started:** 2026-12-26 (plan) · **Next:** P0-01 and P1-01 (independent)

Legend: ⬜ not started · 🔄 in progress · ⛔ blocked · ✅ done · 🚫 won't do

Update this file when starting, finishing or blocking a task.

| Task | Owner | Effort | Status | Commit / date |
|---|---|---|---|---|
| **Phase 0: account** | | | | |
| [P0-01 Prepare the AWS account and the CLI](phase-0-account/01-account-and-cli.md) | Gustavo | S | ⬜ | |
| **Phase 1: portable code** | | | | |
| [P1-01 One instrumentation hook](phase-1-portable-code/01-single-instrumentation.md) | Claude | S | ⬜ | |
| [P1-02 Host-neutral environment and commit](phase-1-portable-code/02-deploy-env.md) | Claude | S | ⬜ | |
| [P1-03 Google private key from Parameter Store](phase-1-portable-code/03-private-key-parameter-store.md) | Claude | M | ⬜ | |
| [P1-04 One trusted client IP](phase-1-portable-code/04-client-ip.md) | Claude | S | ⬜ | |
| [P1-05 Own route for the Sentry tunnel](phase-1-portable-code/05-sentry-tunnel.md) | Claude | S | ⬜ | |
| [P1-06 Node 24, pnpm 11 and the Amplify build](phase-1-portable-code/06-node-pnpm-amplify-build.md) | Claude | M | ⬜ | |
| **Phase 2: pilot** | | | | |
| [P2-01 Create the app and deploy `staging`](phase-2-pilot/01-create-app.md) | Both | M | ⬜ | |
| [P2-02 Hostname and external services](phase-2-pilot/02-hostname-and-services.md) | Gustavo | S | ⬜ | |
| [P2-03 Measure and set the client IP](phase-2-pilot/03-client-ip-measurement.md) | Both | S | ⬜ | |
| [P2-04 Validate every feature](phase-2-pilot/04-validation.md) | Both | L | ⬜ | |
| [P2-05 Measure usage, go / no-go](phase-2-pilot/05-usage-and-decision.md) | Both | S | ⬜ | |
| **Phase 3: production** | | | | |
| [P3-01 Privacy policy and analytics](phase-3-production/01-policy-and-analytics.md) | Claude | M | ⬜ | |
| [P3-02 Deploy production without the domain](phase-3-production/02-production-environment.md) | Both | M | ⬜ | |
| [P3-03 Rehearse the switch with staging](phase-3-production/03-rehearse-with-staging.md) | Both | S | ⬜ | |
| [P3-04 Switch gustavoai.dev](phase-3-production/04-cutover.md) | Both | M | ⬜ | |
| **Phase 4: clean-up** | | | | |
| [P4-01 Two weeks of watching](phase-4-cleanup/01-stabilise.md) | Both | S | ⬜ | |
| [P4-02 Remove Vercel](phase-4-cleanup/02-remove-vercel.md) | Both | M | ⬜ | |

## Decisions log

- 2026-12-26: plan written directly on `staging` (Gustavo).

## Learnt on the way

Values and behaviours later tasks need (Amplify app name, client-IP hops, build CPU…). No secrets.

- 2026-12-26: the repository has **two** `instrumentation.ts`; the 2026-12-06 build compiled only
  the root one, so server-side Sentry was not initialised in it (P1-01).

## Production steps still to run

None yet.
