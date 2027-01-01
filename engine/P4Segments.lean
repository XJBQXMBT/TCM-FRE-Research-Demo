-- Frozen documentary fragments only. No symptom-to-formula inference.
namespace P4Segments
inductive Segment where
  | a91 | b91 | a372 | b372 | a323
  deriving DecidableEq
inductive Outlet where
  | sini | guizhi
  deriving DecidableEq
open Segment Outlet

def clause : Segment → Nat
  | a91 | b91 => 91
  | a372 | b372 => 372
  | a323 => 323

def direct : Segment → Outlet
  | a91 | a372 | a323 => sini
  | b91 | b372 => guizhi

-- Literal surface/interior mention in the selected method span, not pathology.
inductive Side where | interior | surface deriving DecidableEq
def explicitSide : Segment → Option Side
  | a91 | a372 => some .interior
  | b91 | b372 => some .surface
  | a323 => none

theorem clauseAloneFails : ¬ ∃ f : Nat → Outlet, ∀ s, f (clause s) = direct s := by
  rintro ⟨f,h⟩
  have eq : sini = guizhi := (h a372).symm.trans (h b372)
  cases eq

theorem agreementOnMarked (s t : Segment) (k : Side)
    (hs : explicitSide s = some k) (ht : explicitSide t = some k) :
    direct s = direct t := by
  cases s <;> cases t <;> cases k <;> cases hs <;> cases ht <;> rfl

theorem converseFails : direct a323 = direct a91 ∧ explicitSide a323 ≠ explicitSide a91 :=
  by decide

def explain (s : Segment) := (direct s, explicitSide s)
theorem preserve (s : Segment) : (explain s).1 = direct s := rfl

#print axioms clauseAloneFails
#print axioms agreementOnMarked
#print axioms converseFails
#print axioms preserve
end P4Segments
