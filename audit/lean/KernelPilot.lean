import Lean
import MC01Rule

open Lean MathCore01
namespace KernelPilot

structure SpanPacket where
  start : Nat
  «end» : Nat
  quote : String
  deriving FromJson
structure SlotPacket where
  id : String
  role : String
  time : String
  source : SpanPacket
  deriving FromJson
structure OutcomePacket where
  kind : String
  mode : String
  code : String
  literalMode : String
  deriving FromJson
structure RulePacket where
  id : String
  world : String
  corpus : String
  clause : Nat
  ordinal : Nat
  source : SpanPacket
  slots : List SlotPacket
  scopeExpr : List String
  guardExpr : List String
  out : OutcomePacket
  deriving FromJson
structure ScopePacket where
  registry : String
  patient : String
  episode : String
  assessment : String
  «at» : Nat
  cutoff : Nat
  deriving FromJson
structure EvidencePacket where
  id : String
  rule : String
  slot : String
  role : String
  time : String
  state : String
  registry : String
  patient : String
  episode : String
  assessment : String
  «at» : Nat
  visible : Nat
  deriving FromJson
structure Packet where
  mode : String
  scope : ScopePacket
  rules : List RulePacket
  evidence : List EvidencePacket
  deriving FromJson

def lit (s : String) : Bool :=
  !s.isEmpty && s.length ≤ 300 && !(s.toList.head?.any Char.isWhitespace) &&
  !(s.toList.getLast?.any Char.isWhitespace)
def unique (xs : List String) : Bool := xs.eraseDups.length == xs.length
def spanOk (x : SpanPacket) : Bool :=
  decide (x.start < x.end ∧ x.end ≤ 100000) && lit x.quote
def spanCore (x : SpanPacket) : FTIR.Span := ⟨x.start,x.end,x.quote⟩
def slotCore (x : SlotPacket) : FTIR.AnchoredAtom := ⟨spanCore x.source,x.role,x.time⟩

def lookupSlot (name : String) (slots : List SlotPacket) : Option Nat :=
  (slots.map (·.id)).idxOf? name

def parsePostfix (slots : List SlotPacket) (tokens : List String) : Except String FTIR.Expr := do
  if tokens.isEmpty || tokens.length > 128 then throw "postfix-length"
  let s ← tokens.foldlM (fun st op =>
    match op, st with
    | "top", _ => .ok (.top::st)
    | "not", a::r => .ok (.neg a::r)
    | "and", b::a::r => .ok (.and a b::r)
    | "or", b::a::r => .ok (.or a b::r)
    | _, _ =>
        if op.startsWith "atom:" then
          match lookupSlot (op.drop 5) slots with
          | some i => .ok (.atom i::st)
          | none => .error "postfix-unknown-slot"
        else .error "postfix-invalid-operator") []
  match s with
  | [e] => pure e
  | _ => throw "postfix-invalid-stack"

def parseMode : String → Except String NormMode
  | "permits" => .ok .permits
  | "prescribes" => .ok .prescribes
  | "prohibits" => .ok .prohibits
  | "requires" => .ok .requires
  | _ => .error "invalid-mode"

def makeConclusion (r : RulePacket) (src : SourceRef) : Except String Conclusion := do
  match r.out.kind with
  | "formula" => return .normative (← parseMode r.out.mode) (.formula ⟨r.world,r.out.code⟩)
  | "method" => return .normative (← parseMode r.out.mode) (.method ⟨r.world,r.out.code⟩)
  | "procedureReference" =>
    if r.out.mode == "reference" then return .procedureReference src else throw "invalid-reference-mode"
  | "observation" => if r.out.mode == "observation" then return .observation src else throw "invalid-observation-mode"
  | "prediction" => if r.out.mode == "prediction" then return .prediction src else throw "invalid-prediction-mode"
  | _ => throw "invalid-out-kind"

def makeRule (r : RulePacket) : Except String ScopedRule := do
  if !([r.id,r.world,r.corpus,r.out.code,r.out.literalMode].all lit) ||
       !(spanOk r.source) || r.clause == 0 ||
       r.slots.length > 50 || !(unique (r.slots.map (·.id))) ||
       !(r.slots.all (fun s => [s.id,s.role,s.time].all lit && spanOk s.source)) then
    throw "invalid-rule-data"
  let src : SourceRef := ⟨r.corpus,r.clause,spanCore r.source⟩
  pure ⟨⟨r.corpus,r.clause,r.ordinal⟩,⟨r.world⟩,src,r.out.literalMode,
    ← parsePostfix r.slots r.scopeExpr, ← parsePostfix r.slots r.guardExpr,
    r.slots.map slotCore, ← makeConclusion r src⟩

def evOk (e : EvidencePacket) : Bool :=
  [e.id,e.rule,e.slot,e.role,e.time,e.registry,e.patient,e.episode,e.assessment].all lit &&
  (e.state == "Y" || e.state == "N") && decide (e.at ≤ e.visible ∧ e.visible ≤ 2147483647)

def fitsScope (q : ScopePacket) (r : RulePacket) (s : SlotPacket) (e : EvidencePacket) : Bool :=
  e.registry == q.registry && e.patient == q.patient && e.episode == q.episode &&
  e.assessment == q.assessment && e.rule == r.id &&
  e.slot == s.id && e.role == s.role && e.time == s.time &&
  decide (e.at ≤ q.at ∧ e.visible ≤ q.cutoff)

structure Resolved where
  key : String
  positiveIds : List String
  negativeIds : List String
  state : Except Fault Truth

def resolve
    (q : ScopePacket) (r : RulePacket) (all : List EvidencePacket) (s : SlotPacket) : Resolved :=
  let hits := all.filter (fitsScope q r s)
  let pos := (hits.filter (fun e => e.state == "Y")).map (·.id)
  let neg := (hits.filter (fun e => e.state == "N")).map (·.id)
  let pin (e : String) : SourceRef := ⟨r.corpus,r.clause,⟨0,0,e⟩⟩
  ⟨s.id,pos,neg,project ⟨pos.map pin,neg.map pin⟩⟩

def truthName : Truth → String
  | .y => "Y" | .n => "N" | .u => "U"

def faultName : Fault → String
  | .badArity => "bad-arity" | .invalidSlot => "invalid-slot"
  | .disputedEvidence => "disputed-evidence" | .invalidOverlay => "invalid-overlay"
  | .unknownKey => "unknown-key" | .duplicateKey => "duplicate-key"

def resolvedName (x : Resolved) : String :=
  match x.state with
  | .ok t => truthName t
  | .error _ => "C"

def modeName : NormMode → String
  | .permits => "permits" | .prescribes => "prescribes"
  | .prohibits => "prohibits" | .requires => "requires"

def terminalJson (r : RulePacket) (a : Conclusion) : Json :=
  let (kind,mode,code) := match a with
    | .normative m (.formula f) => ("formula",modeName m,f.code)
    | .normative m (.method x) => ("method",modeName m,x.code)
    | .normative m (.opaqueReference _) => ("opaqueReference",modeName m,r.out.code)
    | .procedureReference _ => ("procedureReference","reference",r.out.code)
    | .observation _ => ("observation","observation",r.out.code)
    | .prediction _ => ("prediction","prediction",r.out.code)
    | .assessment _ => ("assessment","assessment",r.out.code)
    | .explanation _ => ("explanation","explanation",r.out.code)
  Json.mkObj [("kind",toJson kind),("mode",toJson mode),("code",toJson code)]

def candidate? (t : Truth) (c : Conclusion) : Option String :=
  match t,c with
  | .y,.normative .permits (.formula f) => some f.code
  | .y,.normative .prescribes (.formula f) => some f.code
  | _,_ => none

def spanJSON (s : SpanPacket) : Json :=
  Json.mkObj [("start",toJson s.start),("end",toJson s.end),("quote",toJson s.quote)]

def nextMissing (rule : ScopedRule) (slots : List Resolved) (values : List Truth)
    (actual : Truth) : Option String :=
  if actual != .u then none
  else
    (slots.zipIdx.find? fun (_,i) =>
      if values[i]? != some .u then false
      else
        [.y,.n].any (fun new =>
          let hypothesis := values.set i new
          match applyRule rule hypothesis with
          | .ok a => a.result != actual
          | .error _ => false)).map (fun t => t.1.key)

def row (r : RulePacket) (slots : List Resolved) (status : String)
    (scope guard result : Option String) (next : Option String) (target : Json) (c : Option String) : Json :=
  Json.mkObj [
    ("id",toJson r.id),("world",toJson r.world),("corpus",toJson r.corpus),("clause",toJson r.clause),
    ("status",toJson status),("scope",toJson scope),("guard",toJson guard),("result",toJson result),
    ("source",spanJSON r.source),("target",target),("candidate",toJson c),("next",toJson next),
    ("slots",toJson (slots.map fun s =>
        Json.mkObj [("key",toJson s.key),("state",toJson (resolvedName s)),
                    ("positiveIds",toJson s.positiveIds),("negativeIds",toJson s.negativeIds)]))]

def executeRule (q : ScopePacket) (pack : RulePacket) (all : List EvidencePacket) : Except String Json := do
  let rule ← makeRule pack
  let slots := pack.slots.map (resolve q pack all)
  if let some contested := slots.find? (fun r => resolvedName r == "C") then
    return row pack slots "conflict" none none (some "C") (some contested.key) Json.null none
  let values ← slots.mapM (fun s => s.state.mapError faultName)
  let a ← (applyRule rule values).mapError faultName
  let statuses := match a.result with | .y => "matched" | .n => "closed" | .u => "ask"
  let target := if a.result == .y then terminalJson pack a.out else Json.null
  return row pack slots statuses (some (truthName a.scopeResult)) (some (truthName a.guardResult))
    (some (truthName a.result)) (nextMissing rule slots values a.result) target (candidate? a.result a.out)

def execute (p : Packet) : Except String (List Json) := do
  let q := p.scope
  if p.mode != "synthetic-only" || !([q.registry,q.patient,q.episode,q.assessment].all lit) ||
      !(decide (q.at ≤ q.cutoff ∧ q.cutoff ≤ 2147483647)) ||
      p.rules.isEmpty || p.rules.length > 32 || !(unique (p.rules.map (·.id))) ||
      (p.rules.map (fun r => (r.corpus,r.clause,r.ordinal))).eraseDups.length != p.rules.length ||
      p.evidence.length > 200 || !(p.evidence.all evOk) || !(unique (p.evidence.map (·.id))) then
    throw "invalid-packet"
  p.rules.mapM (fun r => executeRule q r p.evidence)

theorem noCandidateUnderUnknown (c : Conclusion) : candidate? .u c = none := by
  cases c <;> rfl
theorem noCandidateUnderNegative (c : Conclusion) : candidate? .n c = none := by
  cases c <;> rfl
theorem methodNotFormula (m : NormMode) (p : ProcedureId) :
    candidate? .y (.normative m (.method p)) = none := by
  cases m <;> rfl

def answer (xs : Except String (List Json)) : Json :=
  let (status,r,problem) := match xs with
    | .ok r => ("ok",r,none)
    | .error e => ("refused",[],some e)
  Json.mkObj [("status",toJson status),("rows",toJson r),("error",toJson problem),
              ("formal",toJson false),("coverage_delta",toJson (0 : Nat)),
              ("kernel",toJson ("MathCore01.ScopedRule/applyRule" : String))]

open Std.Internal.Parsec Std.Internal.Parsec.String

private def expectChar (target : Char) : Parser Unit := do
  unless (← any) == target do fail "unexpected delimiter"

mutual
  private partial def strictValue : Parser Json := do
    ws
    match ← peek! with
    | '{' =>
      skip; ws
      if (← peek!) == '}' then
        skip; ws
        return .obj ∅
      else
        return .obj (← strictObject ∅)
    | '[' =>
      skip; ws
      if (← peek!) == ']' then
        skip; ws
        return .arr #[]
      else
        return .arr (← strictArray #[])
    | _ => Lean.Json.Parser.anyCore

  private partial def strictObject (acc : Std.TreeMap.Raw String Json) :
      Parser (Std.TreeMap.Raw String Json) := do
    expectChar '"'
    let k ← Lean.Json.Parser.str
    if acc.contains k then fail "duplicate field"
    ws
    expectChar ':'
    let v ← strictValue
    let used := acc.insert k v
    match ← any with
    | '}' => ws; return used
    | ',' => ws; strictObject used
    | _ => fail "expected closing brace or comma"

  private partial def strictArray (acc : Array Json) : Parser (Array Json) := do
    let v ← strictValue
    let used := acc.push v
    match ← any with
    | ']' => ws; return used
    | ',' => ws; strictArray used
    | _ => fail "expected closing bracket or comma"
end

def parseStrict (s : String) : Except String Json :=
  if s.length > 120000 then .error "receipt exceeds limit"
  else Parser.run (do let j ← strictValue; eof; pure j) s

end KernelPilot

def main : IO Unit := do
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    let out := if line.length > 120000 then .error "packet-too-long"
        else (KernelPilot.parseStrict line >>= fromJson? >>= KernelPilot.execute)
    stdout.putStrLn (KernelPilot.answer out).compress

