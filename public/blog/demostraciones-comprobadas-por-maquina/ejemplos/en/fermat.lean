-- BLOG-31. A statement that looks like Fermat's Last Theorem and is false.
-- The example is Kevin Buzzard's (Xena Project, 12 November 2026).
-- Checked with Lean 4.37.1, without mathlib.

def Fermat : Prop :=
  ∀ a b c n : Nat, n ≥ 3 → a ^ n + b ^ n ≠ c ^ n

theorem fermat_is_false : ¬ Fermat :=
  fun h => h 0 0 0 3 (by decide) rfl

#print axioms fermat_is_false   -- depends on no axioms
