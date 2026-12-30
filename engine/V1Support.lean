import Fill
namespace FTIR
/-- 仅固定表达式与三态槽。不适用于删除事件后重新绑定的适配器。 -/
def withhold (v : Nat → Ev) (i j : Nat) : Ev := if j = i then .u else v j

theorem positive_extension (e : Expr) (x y : Nat → Ev)
    (h : ∀ i, Extends (x i) (y i)) (pos : eval e x = .y) : eval e y = .y := by
  have p := fill_preserves e x y h
  simp [Extends, pos] at p
  exact p.symm

theorem required_slots (e : Expr) (base full : Nat → Ev)
    (test : ∀ i, base i = .u → full i ≠ .u → eval e (withhold full i) ≠ .y)
    (sub : Nat → Ev) (lo : ∀ i, Extends (base i) (sub i))
    (hi : ∀ i, Extends (sub i) (full i)) (ok : eval e sub = .y) :
    ∀ i, sub i = full i := by
  intro i
  rcases hi i with hu | same
  · by_cases h : full i = .u
    · exact hu.trans h.symm
    have empty : base i = .u := (lo i).elim id (fun p => p.trans hu)
    exfalso
    apply test i empty h
    apply positive_extension e sub _ _ ok
    intro j
    by_cases eq : j = i
    · subst j; exact Or.inl hu
    · simpa [withhold, eq] using hi j
  · exact same

#print axioms positive_extension
#print axioms required_slots
end FTIR
namespace FTIR
def confirms (e : Expr) (full : Nat → Ev) : Bool :=
  match eval e full with
  | .y => true
  | _ => false

theorem confirmed_fill (e : Expr) (base full : Nat → Ev)
    (checked : confirms e full = true)
    (consistent : ∀ i, Extends (base i) (full i)) :
    eval e full = .y ∧ ∀ i, base i ≠ .u → full i = base i := by
  constructor
  · unfold confirms at checked
    split at checked
    · assumption
    · contradiction
  · intro i h
    exact ((consistent i).resolve_left h).symm

example : confirms (.and (.atom 0) (.neg (.atom 1))) (fun i => if i = 0 then .y else .n) = true := by decide
example : confirms (.and (.atom 0) (.neg (.atom 1))) (fun _ => .u) = false := by decide
#print axioms confirmed_fill
end FTIR
