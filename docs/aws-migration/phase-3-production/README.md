# Phase 3: production

**Outcome:** `gustavoai.dev` and `www.gustavoai.dev` are served by Amplify. Vercel keeps deploying
`main`, ready to take the domain back.

| Task | What | Who |
|---|---|---|
| [P3-01](01-policy-and-analytics.md) | Privacy policy and the replacement for Vercel Analytics | Claude |
| [P3-02](02-production-environment.md) | Paid AWS plan, production variables, deployment on the Amplify URL | Both |
| [P3-03](03-rehearse-with-staging.md) | The same switch, tried on `staging.gustavoai.dev` | Both |
| [P3-04](04-cutover.md) | The switch and the way back | Both |

Needs the **go** of P2-05.

**Exit criteria**
- [ ] Both hostnames answer from Amplify with valid certificates
- [ ] A real free booking and a real sign-in from the published mobile app work
- [ ] Stripe webhooks and the three cron jobs answer 200
- [ ] The rollback was tried in the rehearsal and its records are written down
