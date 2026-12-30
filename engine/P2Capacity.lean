import Std

namespace P2Capacity
inductive Answer where
  | yes | no | unknown | conflict

def additions : Answer → List Bool
  | .yes => [true]
  | .no => [false]
  | .unknown => []
  | .conflict => [true, false]

def admit (n : Nat) (a : Answer) : Option (List Bool) :=
  if n + (additions a).length ≤ 120 then some (additions a) else none

theorem atomic {n : Nat} {a : Answer} {xs : List Bool}
    (h : admit n a = some xs) : xs = additions a ∧ n + xs.length ≤ 120 := by
  unfold admit at h
  split at h
  · cases h
    exact ⟨rfl, by assumption⟩
  · contradiction

theorem both (n : Nat) :
    admit n .conflict = some [true,false] ↔ n ≤ 118 := by
  simp [admit, additions]

theorem noPartial (n : Nat) (b : Bool) : admit n .conflict ≠ some [b] := by
  intro h
  have eq := (atomic h).1
  simp [additions] at eq

theorem unrecorded (n : Nat) (h : n ≤ 120) : admit n .unknown = some [] := by
  simp [admit, additions, h]

#print axioms atomic
#print axioms both
#print axioms noPartial
#print axioms unrecorded
end P2Capacity

open P2Capacity
def main : IO Unit := do
  for n in [:121] do
    for (s,a) in [("Y",Answer.yes),("N",.no),("U",.unknown),("C",.conflict)] do
      let out := match admit n a with
        | none => "reject"
        | some xs => "ok" ++ String.join (xs.map fun b => if b == true then "Y" else "N")
      IO.println s!"{n} {s} {out}"
