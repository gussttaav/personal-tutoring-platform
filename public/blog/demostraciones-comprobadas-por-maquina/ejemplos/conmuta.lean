-- BLOG-31. Una demostración es un programa. El segundo teorema da error a propósito.
-- Comprobado con Lean 4.37.1, sin mathlib.

theorem conmuta (p q : Prop) : p ∧ q → q ∧ p :=
  fun ⟨hp, hq⟩ => ⟨hq, hp⟩

theorem conmuta_mal (p q : Prop) : p ∧ q → q ∧ p :=
  fun ⟨hp, hq⟩ => ⟨hp, hq⟩
