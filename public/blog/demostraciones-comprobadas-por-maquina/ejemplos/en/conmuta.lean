-- BLOG-31. A proof is a program. The second theorem fails on purpose.
-- Checked with Lean 4.37.1, without mathlib.

theorem swap (p q : Prop) : p ∧ q → q ∧ p :=
  fun ⟨hp, hq⟩ => ⟨hq, hp⟩

theorem swap_wrong (p q : Prop) : p ∧ q → q ∧ p :=
  fun ⟨hp, hq⟩ => ⟨hp, hq⟩
