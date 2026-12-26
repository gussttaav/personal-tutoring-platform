# P2-05: Measure usage, then go / no-go

**Tag:** `AWS-P2-05` · **Owner:** Both; Gustavo decides · **Effort:** S (a week of waiting)

## TL;DR

Measure what a build and a week cost, project a month of production and decide.

## Steps

1. From the usage page of the Amplify console, note vCPU-h, GB-h, requests and transfer before and
   after **one build**, and after a week.
2. Production traffic was never measured (Vercel's analytics count ~14 page views a day, without
   bots). Get it from Vercel's Usage page: requests, transfer, active CPU and ISR reads of the
   last 30 days.
3. Project a month: builds × cost per build × 2 environments + traffic.

| | One build | A week | Projected month | Basic | % |
|---|---|---|---|---|---|
| vCPU-h | | | | 5 | |
| GB-h | | | | 400 | |
| Requests | | | | 1M | |
| Transfer (GB) | | | | 100 | |
| CloudWatch (USD) | | | | not included | |

## Decision

**Go** if every row of P2-04 passes, the client IP is stable (P2-03) and the month fits in Basic
under 50%.

- Between 50% and 100%: go with **Pro** (20 USD), or build in GitHub Actions and deploy with
  `--prebuilt`, which takes builds out of the allowance.
- Over 100%, or a failure with no fix: **no-go**.

On a no-go: put the Stripe test endpoint back, delete the Amplify app, the role, the parameter and
the DNS record, keep Phase 1, and choose between Vercel Hobby and Vercel Pro. Hobby's terms do not
allow commercial use.

## Triggers to move from Basic to Pro later

50% of any allowance before mid-month · a surge of bots · a pause that would cost more than 20 USD.
Alerts come at 50, 80 and 100%, and the upgrade is immediate.

## Acceptance criteria

The table is filled in and the decision, with its date, is in STATUS.md.
