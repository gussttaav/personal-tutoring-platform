-- BLOG-31. Dos formas de que un teorema falso compile, y cómo se ven.
-- Comprobado con Lean 4.37.1, sin mathlib.

theorem todo_es_cero (n : Nat) : n = 0 := by
  sorry

#print axioms todo_es_cero   -- [sorryAx]

def siempreSi (_ : Nat) : Bool := true

@[implemented_by siempreSi]
def esPar (n : Nat) : Bool := n % 2 == 0

theorem tres_es_par : esPar 3 = true := by native_decide
theorem tres_no_es_par : esPar 3 = false := by decide

theorem absurdo : 0 = 1 := by
  have h := tres_es_par
  rw [tres_no_es_par] at h
  contradiction

#print axioms absurdo   -- [tres_es_par._native.native_decide.ax_1_1]
