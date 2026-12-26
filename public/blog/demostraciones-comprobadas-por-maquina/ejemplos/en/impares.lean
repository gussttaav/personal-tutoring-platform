-- BLOG-31. The sum of the first n odd numbers is n².
-- Checked with Lean 4.37.1, without mathlib.

def sumOdds : Nat → Nat
  | 0     => 0
  | n + 1 => sumOdds n + (2 * n + 1)

theorem sum_odds (n : Nat) : sumOdds n = n * n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sumOdds, ih]
    grind

#eval (List.range 6).map sumOdds   -- [0, 1, 4, 9, 16, 25]
#print axioms sum_odds             -- [propext, Classical.choice, Quot.sound]
#print sum_odds                    -- the term the kernel checks
