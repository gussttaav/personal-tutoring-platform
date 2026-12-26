-- BLOG-31. This file fails on purpose: these are the errors quoted in the article.
-- Checked with Lean 4.37.1, without mathlib.

def sumOdds : Nat → Nat
  | 0     => 0
  | n + 1 => sumOdds n + (2 * n + 1)

-- The last step is missing: Lean shows the goal still to be proved.
theorem unfinished (n : Nat) : sumOdds n = n * n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sumOdds, ih]

-- The statement is false: the tactic finds no proof.
theorem wrong_statement (n : Nat) : sumOdds n = n * n + n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sumOdds, ih]
    grind
