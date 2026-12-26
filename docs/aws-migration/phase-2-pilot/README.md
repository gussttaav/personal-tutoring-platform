# Phase 2: pilot

**Outcome:** the `staging` branch also runs on Amplify, on its own hostname, against the test
database and test keys. Every feature is checked there and a month's usage is projected.
Vercel's staging and production are untouched.

| Task | What | Who |
|---|---|---|
| [P2-01](01-create-app.md) | App, role, variables, first deployment | Gustavo runs, Claude prepares |
| [P2-02](02-hostname-and-services.md) | Hostname, Google OAuth, Stripe test webhook | Gustavo |
| [P2-03](03-client-ip-measurement.md) | Measure the proxy chain, set `TRUSTED_PROXY_HOPS` | Both |
| [P2-04](04-validation.md) | The full checklist, e2e included | Both |
| [P2-05](05-usage-and-decision.md) | Usage, then go / no-go | Both |

Needs all of Phase 0 and Phase 1.

**Exit criteria**
- [ ] Every row of P2-04 passes, or has an accepted note
- [ ] The projected month is under 50% of Basic, or the move to Pro is accepted
- [ ] A **go** written in STATUS.md
