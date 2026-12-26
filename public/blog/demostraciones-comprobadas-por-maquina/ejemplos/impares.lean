-- BLOG-31. La suma de los n primeros números impares es n².
-- Comprobado con Lean 4.37.1, sin mathlib.

def sumaImpares : Nat → Nat
  | 0     => 0
  | n + 1 => sumaImpares n + (2 * n + 1)

theorem suma_impares (n : Nat) : sumaImpares n = n * n := by
  induction n with
  | zero => rfl
  | succ n hi =>
    rw [sumaImpares, hi]
    grind

#eval (List.range 6).map sumaImpares   -- [0, 1, 4, 9, 16, 25]
#print axioms suma_impares             -- [propext, Classical.choice, Quot.sound]
#print suma_impares                    -- el término que comprueba el núcleo
