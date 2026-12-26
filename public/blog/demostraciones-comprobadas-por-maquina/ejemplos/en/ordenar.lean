-- BLOG-31. An incomplete specification. The last theorem fails on purpose.
-- Checked with Lean 4.37.1, without mathlib.

def sort (_ : List Nat) : List Nat := []

theorem sort_sorts (l : List Nat) : (sort l).Pairwise (· ≤ ·) := by
  simp [sort]

#eval sort [3, 1, 2]       -- []
#print axioms sort_sorts   -- [propext]

-- The missing half: the result has the same elements as the input.
theorem sort_keeps (l : List Nat) : (sort l).Perm l := by
  simp [sort]
