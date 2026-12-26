-- BLOG-31. Este fichero da errores a propósito: son los que cita el artículo.
-- Comprobado con Lean 4.37.1, sin mathlib.

def sumaImpares : Nat → Nat
  | 0     => 0
  | n + 1 => sumaImpares n + (2 * n + 1)

-- Falta el último paso: Lean enseña el objetivo que queda por demostrar.
theorem sin_terminar (n : Nat) : sumaImpares n = n * n := by
  induction n with
  | zero => rfl
  | succ n hi =>
    rw [sumaImpares, hi]

-- El enunciado es falso: la táctica no encuentra ninguna demostración.
theorem mal_enunciado (n : Nat) : sumaImpares n = n * n + n := by
  induction n with
  | zero => rfl
  | succ n hi =>
    rw [sumaImpares, hi]
    grind
