import FTIRCore
open FTIR
namespace P3Known

/-- In this three-valued kernel a positive or negative observation is required. -/
def known (i : Nat) : Expr := .or (.atom i) (.neg (.atom i))

theorem known_iff (i : Nat) (v : Nat → Ev) :
    eval (known i) v = .y ↔ v i = .y ∨ v i = .n := by
  change join (v i) (neg (v i)) = .y ↔ _
  cases v i <;> decide

theorem missing (i : Nat) (v : Nat → Ev) (h : v i = .u) :
    eval (known i) v = .u := by
  change join (v i) (neg (v i)) = .u
  rw [h]
  rfl

theorem guarded (g : Expr) (i : Nat) (v : Nat → Ev) :
    eval (.and g (known i)) v = .y ↔
       eval g v = .y ∧ (v i = .y ∨ v i = .n) := by
  rw [← known_iff]
  change meet (eval g v) (eval (known i) v) = .y ↔ _
  cases eval g v <;> cases eval (known i) v <;> decide

#print axioms known_iff
#print axioms missing
#print axioms guarded
end P3Known
