# Phase 4: clean-up

**Outcome:** Amplify has run for two weeks without trouble, and nothing in the code, the docs or
the accounts depends on Vercel.

| Task | What | Who |
|---|---|---|
| [P4-01](01-stabilise.md) | Two weeks of watching | Both |
| [P4-02](02-remove-vercel.md) | Remove Vercel | Both |

**Exit criteria**
- [ ] Two weeks without a rollback and with usage under the triggers of P2-05
- [ ] `grep -rni vercel src .github *.mjs *.ts package.json` returns only history comments
- [ ] CLAUDE.md describes Amplify
- [ ] This folder archived in `docs/archive/` with a SUMMARY.md and a line in INDEX.md
