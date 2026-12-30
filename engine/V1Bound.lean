import KernelPilot
import V1Support
open FTIR KernelPilot
namespace V1Bound
def value (v : List Ev) (i : Nat) : Ev := v[i]?.getD .u
def valid (e : Expr) (v : List Ev) : Bool :=
  confirms e (value v) && (List.range v.length).all
    (fun i => decide (eval e (withhold (value v) i) = .u))

theorem minimal (e : Expr) (v : List Ev) (h : valid e v = true) :
    eval e (value v) = .y ∧ ∀ sub : Nat → Ev, (∀ i, Extends (sub i) (value v i)) →
      eval e sub = .y → ∀ i, sub i = value v i := by
  simp only [valid, Bool.and_eq_true] at h
  obtain ⟨pos,checks⟩ := h
  have empty : ∀ i, Extends .u (value v i) := fun _ => Or.inl rfl
  refine ⟨(confirmed_fill e (fun _ => .u) _ pos empty).1, ?_⟩
  intro sub hi ok
  apply required_slots e (fun _ => .u) (value v) _ sub (fun _ => Or.inl rfl) hi ok
  intro i _ hn
  have lt : i < v.length := by
    apply Decidable.byContradiction
    intro hge
    exact hn (by simp [value, List.getElem?_eq_none (Nat.le_of_not_lt hge)])
  have test := of_decide_eq_true (List.all_eq_true.mp checks i (List.mem_range.mpr lt))
  rw [test]
  decide
#print axioms minimal
end V1Bound
