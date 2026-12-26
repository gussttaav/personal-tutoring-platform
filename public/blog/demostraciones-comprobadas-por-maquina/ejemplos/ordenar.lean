-- BLOG-31. Una especificación incompleta. El último teorema da error a propósito.
-- Comprobado con Lean 4.37.1, sin mathlib.

def ordenar (_ : List Nat) : List Nat := []

theorem ordenar_ordena (l : List Nat) : (ordenar l).Pairwise (· ≤ ·) := by
  simp [ordenar]

#eval ordenar [3, 1, 2]        -- []
#print axioms ordenar_ordena   -- [propext]

-- La mitad que faltaba: el resultado tiene los mismos elementos que la entrada.
theorem ordenar_conserva (l : List Nat) : (ordenar l).Perm l := by
  simp [ordenar]
