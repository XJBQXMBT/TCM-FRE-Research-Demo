-- 只讨论同域、同读法、其余条件已定时的额外合取门。
import MC01Evidence
namespace ExtraGuard
open MathCore01
abbrev State := Option Truth
def gate (a b : State) : State := do
  return FTIR.meet (← a) (← b)
theorem extendsPositive (a b : State) :
    gate a b = some .y ↔ a = some .y ∧ b = some .y := by
  cases a with
  | none => simp [gate]
  | some x =>
    cases b with
    | none => simp [gate]
    | some rhs => cases x <;> cases rhs <;> decide
theorem conflict (a b : State) :
    gate a b = none ↔ a = none ∨ b = none := by
  cases a <;> cases b <;> simp [gate]
theorem chain (a b c : State) : gate (gate a b) c = gate a (gate b c) := by
  have assoc (x rhs z : Truth) : FTIR.meet (FTIR.meet x rhs) z = FTIR.meet x (FTIR.meet rhs z) := by
    cases x <;> cases rhs <;> cases z <;> rfl
  cases a <;> cases b <;> cases c <;> simp [gate,assoc]
#print axioms extendsPositive
#print axioms conflict
#print axioms chain
end ExtraGuard
namespace ExtraGuard
def states : List State := [some .y,some .n,some .u,none]
def code : State → String
  | none => "C"
  | some .y => "Y"
  | some .n => "N"
  | some .u => "U"
#eval states.flatMap fun a => states.map fun b => code a ++ code (gate a b)
end ExtraGuard
namespace ExtraGuard
theorem sibling (a b c : State) (h : gate a b = some .y) : gate a c = c := by
  rw [((extendsPositive _ _).mp h).1]
  cases c with
  | none => rfl
  | some x => cases x <;> rfl
#print axioms sibling
#eval String.intercalate "," (states.flatMap fun a => states.flatMap fun b =>
  states.map fun c => code a ++ code (gate a b) ++ code (gate a c))
end ExtraGuard
