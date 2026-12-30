import FTIRCore
namespace FTIR
def Extends (a b : Ev) : Prop := a = .u ∨ a = b

theorem meet_ext {a b c d : Ev} (h : Extends a b) (g : Extends c d) :
    Extends (meet a c) (meet b d) := by
  cases a <;> cases b <;> cases c <;> cases d <;> simp_all [Extends, meet]

theorem join_ext {a b c d : Ev} (h : Extends a b) (g : Extends c d) :
    Extends (join a c) (join b d) := by
  cases a <;> cases b <;> cases c <;> cases d <;> simp_all [Extends, join]

theorem neg_ext {a b : Ev} (h : Extends a b) : Extends (neg a) (neg b) := by
  cases a <;> cases b <;> simp_all [Extends, neg]

theorem fill_preserves (e : Expr) (x y : Nat → Ev) (h : ∀ i, Extends (x i) (y i)) :
    Extends (eval e x) (eval e y) := by
  induction e with
  | top => exact Or.inr rfl
  | atom i => exact h i
  | and _ _ l r => exact meet_ext l r
  | or _ _ l r => exact join_ext l r
  | neg _ ih => exact neg_ext ih

theorem closed_stays_closed (e : Expr) (x y : Nat → Ev) (h : ∀ i, Extends (x i) (y i))
    (closed : eval e x = .n) : eval e y = .n := by
  have p := fill_preserves e x y h
  simp [Extends, closed] at p
  exact p.symm
#print axioms fill_preserves
#print axioms closed_stays_closed
end FTIR

namespace FTIR
theorem explicit_answer (v : Ev) :
    join v (neg v) = .y ↔ v ≠ .u := by
  cases v <;> decide
theorem omission_counterexample :
    meet .y (join .u (neg .u)) = .u ∧ meet .y (join .u (neg .u)) ≠ .y := by
  decide
#print axioms explicit_answer
#print axioms omission_counterexample
end FTIR
