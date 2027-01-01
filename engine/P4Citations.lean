-- Documentary citations only. The caller supplies the trusted catalogue.
namespace P4Citations
inductive Role where
  | preface | verse | modification | note
  deriving DecidableEq
structure Anchor where
  edition : String
  heading : Nat
  role : Role
  first : Nat
  last : Nat
  deriving DecidableEq

def cite (registry : List Anchor) (target : Nat) (role : Role) (ref : Anchor) : Option Anchor :=
  if ref ∈ registry ∧ ref.heading = target ∧ ref.role = role ∧
      target < ref.first ∧ ref.first ≤ ref.last then some ref else none

theorem exactCitation {registry target role ref result}
    (h : cite registry target role ref = some result) :
    result = ref ∧ ref ∈ registry ∧ ref.heading = target ∧ ref.role = role ∧
      target < ref.first ∧ ref.first ≤ ref.last := by
  unfold cite at h
  split at h
  · rename_i ok
    cases h
    exact ⟨rfl,ok⟩
  · cases h

theorem noBorrow {registry target role ref result}
    (h : cite registry target role ref = some result)
    (target' : Nat) (role' : Role) (change : target ≠ target' ∨ role ≠ role') :
    cite registry target' role' ref = none := by
  obtain ⟨_,_,ht,hr,_⟩ := exactCitation h
  unfold cite
  split
  · rename_i ok
    rcases change with diff | diff
    · exact False.elim (diff (ht.symm.trans ok.2.1))
    · exact False.elim (diff (hr.symm.trans ok.2.2.1))
  · rfl

theorem sameOutletInsufficient {F T : Type} (out : F) (x y : T) (different : x ≠ y) :
    ¬ ∃ infer : F → T, infer out = x ∧ infer out = y := by
  rintro ⟨_,hx,hy⟩
  exact different (hx.symm.trans hy)

#print axioms exactCitation
#print axioms noBorrow
#print axioms sameOutletInsufficient
end P4Citations
