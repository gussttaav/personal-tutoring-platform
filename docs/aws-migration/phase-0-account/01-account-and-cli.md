# P0-01: Prepare the AWS account and the CLI

**Owner:** Gustavo (Claude verifies read-only) · **Effort:** S

## TL;DR

The current account works for the pilot. Tidy up what the tests left, protect the root user and
install a CLI that knows the new Amplify.

## Context (checked 2026-12-26)

- Account on AWS's **free plan**: 146.77 USD of credits, ends on **2027-04-11** or when the
  credits run out, and then the account closes. Fine for the pilot, not for production (P3-02).
- `g-commerce-app` (t3.small, `eu-west-1`) has been running since 2026-10-13 at ~22 USD/month,
  with a 20 GB volume and an Elastic IP. It was only for tests.
- The CLI installed with snap is 2.35.21, the newest in that channel, and lacks `amplifygen3`.

## Steps

1. **EC2.** Check nothing on the machine is worth keeping, then terminate the instance. Confirm
   the volume is gone and release the Elastic IP (an unattached one is billed).
2. **Root user.** Turn on MFA.
3. **Budget.** Keep the two that exist; make sure their alerts reach an inbox you read.
4. **CLI.** Remove the snap and use the
   [official installer](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html).
   Then `aws login` again.

## Acceptance criteria

- `aws amplifygen3 help` answers, and `aws sts get-caller-identity` shows the right account.
- Read-only check in `eu-west-1`: no running instances, no orphan volumes, no Elastic IPs.

## Gotchas

- Terminating is permanent and deletes the volume if it is set to go with the instance.
- The console can also create the Amplify app, but it deploys to `production` straight away.
  That is why the plan uses the CLI, which creates the app without deploying.
