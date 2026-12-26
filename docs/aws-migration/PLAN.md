# Migration from Vercel to AWS Amplify: plan

**Started:** 2026-12-26 · **Tag:** `AWS-PN-NN` · **Progress:** [STATUS.md](STATUS.md)

Move the hosting of gustavoai.dev from Vercel Hobby to the new AWS Amplify, keeping every
feature. Supabase, Upstash, Stripe, Zoom, Resend, Google, cron-job.org and Cloudflare DNS stay
where they are: only what serves the Next.js app changes.

## Why

- Vercel Hobby is close to its limits (ISR reads had reached 864k of 1M on 2026-11-29, before
  `PERF-12` shipped on 2026-12-06), and its terms allow only non-commercial use.
- The alternative without a migration is Vercel Pro (20 USD/month). It stays open until the
  cutover: Phase 1 is worth keeping either way.

## How to run this plan

One task = one session = one commit (or PR). Start a session with:

> Implement `docs/aws-migration/<phase>/<task>.md`

Each session: read this file, STATUS.md and the task; do **only** that task; run its test plan;
update STATUS.md (status, date, anything learnt that later tasks need). If a check fails, stop
and report. Do not widen the task.

**Owner** in each task says who acts. Gustavo runs everything that signs in, enters a secret,
changes DNS, accepts terms or creates resources in AWS; Claude writes code, prepares commands
and verifies read-only. No secret value is ever pasted in a chat, a commit or these files.

## Phases

| Phase | Outcome | Can be undone by |
|---|---|---|
| [0. Account](phase-0-account/README.md) | The AWS account and the CLI are ready | n/a |
| [1. Portable code](phase-1-portable-code/README.md) | The same commit runs on Vercel and on Amplify | Reverting commits |
| [2. Pilot](phase-2-pilot/README.md) | `staging` also runs on Amplify, on its own hostname. Ends in **go / no-go** | Deleting the Amplify app |
| [3. Production](phase-3-production/README.md) | gustavoai.dev is served by Amplify | Restoring the Vercel DNS records |
| [4. Clean-up](phase-4-cleanup/README.md) | Vercel removed from code, docs and account | Not after the project is deleted |

Order: 0 and 1 can run at the same time. 2 needs both. 3 needs a **go**.

## Decisions

Taken:

| # | Decision | Why |
|---|---|---|
| D1 | The **new** Amplify (docs: `docs.aws.amazon.com/amplify/latest/userguide`, CLI `aws amplifygen3`), not classic "Amplify Hosting" | Classic supports Next.js 12–15 only and has no on-demand ISR; we run 16.2 and rely on `revalidateTag` |
| D2 | Region `eu-west-1` (Ireland) | Production Supabase is there; Vercel functions run in `iad1` today |
| D3 | Basic plan (0 USD) for the pilot and to start production | See [Limits](#limits-that-shape-the-plan). Pro (20 USD) if a trigger in P2-05 fires |
| D4 | The Google private key lives in SSM Parameter Store | It is ~1.75 KB and the variables do not fit in 4 KB with it |
| D5 | Vercel keeps deploying until Phase 4 | It is the rollback |

Open, with the default the tasks assume:

| # | Question | Default | Needed by |
|---|---|---|---|
| Q1 | What replaces Vercel Web Analytics? | Page views: Cloudflare Web Analytics. Custom events: dropped, except that bookings are already in Supabase | P3-01 |
| Q2 | Pilot hostname | `aws.gustavoai.dev` | P2-02 |

## Limits that shape the plan

From the Amplify docs, read on 2026-12-26. The product became generally available on
2026-11-30, so **re-read the quota and pricing pages before Phase 2 and Phase 3.**

| Limit | Value | Us |
|---|---|---|
| Variables + secrets per environment | 4 KB, names and values as JSON | ~4.4 KB in use; ~2.6 KB without the private key |
| Basic: compute per month | 5 vCPU-h, 400 GB-h, **builds included** | A build is ≤0.14 vCPU-h and ~0.56 GB-h (from Vercel build times), so ~35 builds with no traffic at all |
| Basic: CDN | 1M requests, 100 GB | Total traffic with bots was never measured |
| Basic: environments | 2 (`production`, `preview`), 1 deployment at a time | Enough: `main` and `staging` |
| Basic: at a limit | The site **pauses** until the allowance resets | The main risk of staying on Basic |
| Request timeout / memory | 60 s / 2 GB | `/api/chat` uses 25 s |
| Compute package | 512 MB | 78 MB traced |
| Extracted build | 10,000 files / 1 GB | ~4,700 files / ~566 MB |
| Runtime | Node.js 24, no per-route edge runtime | See P1-06 |

## Risks

| Risk | Handled in |
|---|---|
| Rate limits bypassed with a forged `X-Forwarded-For`; Amplify does not document a client-IP header | P1-04, P2-03 |
| Overlapping `headers()` rules on `/sesion` (Permissions-Policy, COOP, COEP) merged differently, which would break the classroom's camera | P2-04 |
| `Google Calendar` token request failing on Node 24 (it did on Node 22.23.0) | P1-06, P2-04 |
| Two hosts processing the same Stripe test event at once | P2-02 |
| A very new product changing behaviour or price | Go / no-go in P2-05; Vercel kept as rollback |

## Out of scope

Moving Supabase, Redis or DNS. Amplify's own backend, database or auth. Any refactor not needed
to run on both hosts. Changes in the mobile app: it calls the same hostnames.
