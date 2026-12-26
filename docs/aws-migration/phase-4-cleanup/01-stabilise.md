# P4-01: Two weeks of watching

**Tag:** `AWS-P4-01` · **Owner:** Both · **Effort:** S (spread over two weeks)

## TL;DR

Keep Vercel ready while Amplify proves itself with real traffic.

## Checks (days 1, 3, 7 and 14)

- [ ] Amplify usage against its allowance. Fill in: day, vCPU-h, GB-h, requests, GB
- [ ] AWS bill by service: only cents of CloudWatch are expected
- [ ] New errors in Sentry; 5xx in the logs
- [ ] Stripe webhooks: no failed deliveries
- [ ] The three cron jobs: all 200. The booking-payment audit is quiet
- [ ] Response times against P2-04
- [ ] Search Console: coverage and Core Web Vitals

## Act when

- 50% of an allowance before mid-month: move to Pro, or build with `--prebuilt` in GitHub Actions.
- 80%: move to Pro that day. At 100% on Basic the site pauses.
- A failure in sign-in, booking, payment or classroom: P3-04, «Going back».

## Acceptance criteria

Day 14 with no rollback in the previous 14 days. Then restore the DNS TTLs and start P4-02.

## Gotchas

- The rollback is only real if Vercel keeps building `main`. Check it after each deployment.
- An environment variable changed on one host must be changed on the other during these weeks.
