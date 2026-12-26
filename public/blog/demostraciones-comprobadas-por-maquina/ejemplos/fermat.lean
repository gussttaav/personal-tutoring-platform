-- BLOG-31. Un enunciado que parece el último teorema de Fermat y es falso.
-- El ejemplo es de Kevin Buzzard (Xena Project, 12 de noviembre de 2026).
-- Comprobado con Lean 4.37.1, sin mathlib.

def Fermat : Prop :=
  ∀ a b c n : Nat, n ≥ 3 → a ^ n + b ^ n ≠ c ^ n

theorem fermat_es_falso : ¬ Fermat :=
  fun h => h 0 0 0 3 (by decide) rfl

#print axioms fermat_es_falso   -- no depende de ningún axioma
