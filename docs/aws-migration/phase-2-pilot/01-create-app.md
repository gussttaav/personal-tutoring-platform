# P2-01: Create the app and deploy `staging`

**Tag:** `AWS-P2-01` · **Owner:** Gustavo runs; Claude prepares and verifies · **Effort:** M

## TL;DR

Create the Amplify app in Ireland without deploying, restrict `preview` to `staging`, give it a
role that can read one parameter, load the test variables and deploy.

## Before starting

Re-read the quota and pricing pages; note changes in PLAN.md. Confirm the region with
`aws configure get region` (`eu-west-1`).

## Steps

1. **Create** (from the repository root; it connects GitHub and does not deploy):
   `aws amplifygen3 create --name gustavoai --git .`
   Compare `amplify.jsonc` with the committed one and restore what it dropped.
2. **Stop the default triggers.** By default `preview` deploys every push to any branch other than
   `main`, **and** every pull request, and `auto-pr.yml` opens one per branch:

   ```bash
   aws amplifygen3 env edit --env preview --git-branch staging --deploy-on-push enable --deploy-on-pull-request disable --deploy-on-fork-pull-request disable
   ```

   `production` deploys every push to `main` by default. Turn it off until P3-02:

   ```bash
   aws amplifygen3 env edit --env production --deploy-on-push disable
   ```
3. **Parameter.** Store the key of the service account used by staging as a `SecureString`, e.g.
   `/gustavoai/preview/google-private-key`. Read it from a file, not from the command line, so it
   stays out of the shell history, and delete the file.
4. **Role.** One role per environment, trusting `amplifygen3.amazonaws.com` with the
   `aws:SourceAccount` and `aws:SourceArn` conditions of the
   [docs](https://docs.aws.amazon.com/amplify/latest/userguide/add-IAM-roles.html). Permissions:
   - `ssm:GetParameter` on that one parameter (plus `kms:Decrypt` only if it is refused).
   - Writing logs and refreshing the deployment's cache. The docs describe these without listing
     the actions: make one deployment in the default scoped mode, read `SessionPolicy` in
     `aws amplifygen3 deployment get --id <id> --output json`, and copy those statements.
5. **Permission mode.** Parameter Store has no Amplify integration, so the environment needs the
   `full` mode, which grants all the role allows. Assign the role from step 4 first: the one
   Amplify creates has `PowerUserAccess`.
6. **Variables.** Upload the test values with `aws amplifygen3 var upload <file> --env preview
   --secrets <names>`. Same names as staging on Vercel, except:
   - Out: `GOOGLE_PRIVATE_KEY`, and the ones nothing reads (`SENTRY_ORG`, `SENTRY_PROJECT`, the
     four `STRIPE_PRICE_ID_*`).
   - New: `APP_ENV=preview`, `AUTH_TRUST_HOST=true`, `GOOGLE_PRIVATE_KEY_PARAMETER`.
   - Changed: `NEXT_PUBLIC_BASE_URL=https://aws.gustavoai.dev`.
7. **Deploy** `aws amplifygen3 deploy --env preview --logs`, or push to `staging`.

## Acceptance criteria

- The home, a lesson, a post and `/mentoria` answer 200 on the Amplify URL, with prices.
- The booking calendar shows slots (this proves role, parameter and Google on Node 24).
- A push to another branch and a new pull request deploy nothing.
- `aws amplifygen3 var list --env preview` shows the expected names. Total under 4 KB.
- In STATUS: app name, build time, build warnings.

## Gotchas

- **Check that the build sees the secrets.** Prerendering reads prices from Supabase with the
  service-role key. The docs only say that a build in GitHub Actions does not get them.
- Changing a variable takes effect on the next deployment.
- `[skip ci]` in a commit message skips the deployment, and in a merge commit too.
- CloudWatch logs are billed apart and never expire by default: set a retention of 2 weeks.
- `NEXT_PUBLIC_*` values are fixed at build time.

## Out of scope

Anything in `production`.
