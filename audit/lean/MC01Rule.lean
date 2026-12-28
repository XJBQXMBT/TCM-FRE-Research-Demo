import MC01Identity
namespace MathCore01
structure RuleId where
  inventoryVersion : String
  clause : Nat
  ordinal : Nat
  deriving DecidableEq, BEq, Repr
structure WorldId where
  name : String
  deriving DecidableEq, BEq, Repr
inductive Target where
  | formula (f : FormulaId)
  | method (m : ProcedureId)
  | opaqueReference (s : SourceRef)
  deriving BEq, Repr
inductive NormMode where
  | permits | prescribes | prohibits | requires
  deriving DecidableEq, BEq, Repr
inductive Conclusion where
  | normative (mode : NormMode) (target : Target)
  | observation (source : SourceRef)
  | prediction (source : SourceRef)
  | explanation (source : SourceRef)
  | assessment (source : SourceRef)
  | procedureReference (source : SourceRef)
  deriving BEq, Repr
structure ScopedRule where
  id : RuleId
  world : WorldId
  source : SourceRef
  literalMode : String
  clauseScope : FTIR.Expr
  guard : FTIR.Expr
  atoms : List FTIR.AnchoredAtom
  out : Conclusion
  deriving Repr
structure Applied where
  scopeResult : Truth
  guardResult : Truth
  result : Truth
  out : Conclusion
  deriving Repr
def applyRule (r : ScopedRule) (v : List Truth) : Except Fault Applied := do
  let scope ← checkedEval r.atoms.length r.clauseScope v
  let guard ← checkedEval r.atoms.length r.guard v
  pure ⟨scope,guard,FTIR.meet scope guard,r.out⟩

structure DecisionPoint where
  identity : DecisionId
  observedAfter : Option EventId
  phase : String
  deriving BEq, Repr

def exactExpr : FTIR.Expr → FTIR.Expr → Bool
  | .top,.top => true
  | .atom a,.atom b => a == b
  | .neg a,.neg b => exactExpr a b
  | .and a b,.and c d | .or a b,.or c d => exactExpr a c && exactExpr b d
  | _,_ => false
def exactRule (a b : ScopedRule) : Bool :=
  a.id == b.id && a.world == b.world && a.source == b.source &&
  a.literalMode == b.literalMode && exactExpr a.clauseScope b.clauseScope &&
  exactExpr a.guard b.guard && a.atoms == b.atoms && a.out == b.out
/-- A certificate is about an ordered rule pair, one world, exact target, and exact modes. -/
structure Bridge where
  leftRule : ScopedRule
  rightRule : ScopedRule
  world : WorldId
  target : Target
  leftMode : NormMode
  rightMode : NormMode
  witness : SourceRef
  result : Truth
  deriving Repr

def auditBridge (b : Bridge) (l r : ScopedRule) : Truth :=
  match l.out,r.out with
  | .normative lm lt,.normative rm rt =>
    if exactRule l b.leftRule && exactRule r b.rightRule && l.world == b.world &&
       r.world == b.world && lt == b.target && rt == b.target &&
       lm == b.leftMode && rm == b.rightMode then b.result else .u
  | _,_ => .u

structure CompareAxes where
  patient : Truth
  episode : Truth
  decision : Truth
  target : Truth
  readingWorld : Truth
  deriving BEq, Repr
inductive PairStatus where
  | incomparable | noJointHit | insufficient | compatible | conflict
  deriving BEq, Repr
structure Compared where
  left : Truth
  right : Truth
  axes : CompareAxes
  incompatible : Truth
  status : PairStatus
  deriving Repr
def compare (l r : Truth) (a : CompareAxes) (inc : Truth) : Compared :=
  let align := [a.patient,a.episode,a.decision,a.target,a.readingWorld].foldl FTIR.meet .y
  let result :=
    if align == .n then PairStatus.incomparable
    else if l == .n || r == .n then .noJointHit
    else if align == .u || l == .u || r == .u then .insufficient
    else match inc with
      | .y => .conflict
      | .n => .compatible
      | .u => .insufficient
  ⟨l,r,a,inc,result⟩

/-- A replacement removes only exact old IDs and appends explicitly supplied new rules. -/
def applyOverlay (base : List ScopedRule) (remove : List RuleId) (add : List ScopedRule) :
    Except Fault (List ScopedRule) :=
  let b := base.map (·.id)
  let kept := base.filter (fun r => !(remove.contains r.id))
  let combined := kept ++ add
  let keys := combined.map (·.id)
  if b.eraseDups.length != b.length || remove.eraseDups.length != remove.length ||
     !(remove.all b.contains) || (add.any (fun r => b.contains r.id)) || keys.eraseDups.length != keys.length then .error .invalidOverlay
  else .ok combined
end MathCore01
