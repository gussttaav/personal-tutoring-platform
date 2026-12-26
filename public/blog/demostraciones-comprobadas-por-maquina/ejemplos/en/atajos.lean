-- BLOG-31. Two ways to get a false theorem to compile, and how they show up.
-- Checked with Lean 4.37.1, without mathlib.

theorem all_zero (n : Nat) : n = 0 := by
  sorry

#print axioms all_zero   -- [sorryAx]

def alwaysYes (_ : Nat) : Bool := true

@[implemented_by alwaysYes]
def isEven (n : Nat) : Bool := n % 2 == 0

theorem three_is_even : isEven 3 = true := by native_decide
theorem three_is_not_even : isEven 3 = false := by decide

theorem absurd_result : 0 = 1 := by
  have h := three_is_even
  rw [three_is_not_even] at h
  contradiction

#print axioms absurd_result   -- [three_is_even._native.native_decide.ax_1_1]
