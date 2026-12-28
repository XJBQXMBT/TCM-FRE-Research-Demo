import FTIRCore
namespace MathCore01
abbrev Truth := FTIR.Ev
def infoLE (a b : Truth) : Bool := a == .u || a == b
theorem minInfo (a b c d : Truth) :
    (!(infoLE a c && infoLE b d) || infoLE (FTIR.meet a b) (FTIR.meet c d)) = true := by
  cases a <;> cases b <;> cases c <;> cases d <;> decide
theorem maxInfo (a b c d : Truth) :
    (!(infoLE a c && infoLE b d) || infoLE (FTIR.join a b) (FTIR.join c d)) = true := by
  cases a <;> cases b <;> cases c <;> cases d <;> decide
theorem negInfo (a b : Truth) :
    (!infoLE a b || infoLE (FTIR.neg a) (FTIR.neg b)) = true := by
  cases a <;> cases b <;> decide
theorem deMorganMeet (a b : Truth) :
    FTIR.neg (FTIR.meet a b) = FTIR.join (FTIR.neg a) (FTIR.neg b) := by
  cases a <;> cases b <;> rfl
theorem deMorganJoin (a b : Truth) :
    FTIR.neg (FTIR.join a b) = FTIR.meet (FTIR.neg a) (FTIR.neg b) := by
  cases a <;> cases b <;> rfl
theorem negInvolution (a : Truth) : FTIR.neg (FTIR.neg a) = a := by cases a <;> rfl
def notConfirmed (q : Truth) : Truth := if q == .y then .n else .y
#guard infoLE .u .y && !infoLE (notConfirmed .u) (notConfirmed .y)

structure SourceRef where
  corpusVersion : String
  clause : Nat
  span : FTIR.Span
  deriving BEq, Repr
inductive Fault where
  | invalidSlot | badArity | disputedEvidence | invalidOverlay | unknownKey | duplicateKey
  deriving BEq, Repr
structure EvidenceSources where
  positive : List SourceRef
  negative : List SourceRef
  deriving Repr
def project (e : EvidenceSources) : Except Fault Truth :=
  match e.positive.isEmpty,e.negative.isEmpty with
  | true,true => .ok .u
  | false,true => .ok .y
  | true,false => .ok .n
  | false,false => .error .disputedEvidence

def guardWithin (arity : Nat) : FTIR.Expr → Bool
  | .top => true
  | .atom i => i < arity
  | .neg a => guardWithin arity a
  | .and a b | .or a b => guardWithin arity a && guardWithin arity b
def sameArity : Nat → Nat → Bool
  | 0,0 => true
  | Nat.succ a,Nat.succ b => sameArity a b
  | _,_ => false
theorem sameArityRefl (n : Nat) : sameArity n n = true := by
  induction n with
  | zero => rfl
  | succ k hk => exact hk

def checkedEval (arity : Nat) (x : FTIR.Expr) (values : List Truth) : Except Fault Truth :=
  if !(guardWithin arity x) then .error .invalidSlot
  else if !(sameArity values.length arity) then .error .badArity
  else .ok (FTIR.eval x (fun i => values[i]?.getD .u))
theorem badIndexRejected (arity : Nat) (ast : FTIR.Expr) (v : List Truth)
    (h : guardWithin arity ast = false) : checkedEval arity ast v = .error .invalidSlot := by
  unfold checkedEval
  rw [h]
  rfl
theorem validEvaluationPreserved (arity : Nat) (ast : FTIR.Expr) (v : List Truth)
    (h : guardWithin arity ast = true) (hv : v.length = arity) :
    checkedEval arity ast v = .ok (FTIR.eval ast (fun i => v[i]?.getD .u)) := by
  unfold checkedEval
  rw [h,hv,sameArityRefl]
  rfl
#print axioms minInfo
#print axioms maxInfo
#print axioms negInfo
#print axioms deMorganMeet
#print axioms deMorganJoin
#print axioms negInvolution
#print axioms badIndexRejected
#print axioms validEvaluationPreserved
end MathCore01
