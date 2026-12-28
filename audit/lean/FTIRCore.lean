import Init
namespace FTIR
inductive Ev where | n | u | y deriving Repr, DecidableEq, BEq
inductive Kind where
  | characterization | observation | inference | explanation | prediction
  | permission | prohibition | directive | procedure | timing | assessment | question
  deriving Repr, DecidableEq, BEq
structure Span where
  start : Nat
  stop : Nat
  quote : String
  deriving Repr, DecidableEq, BEq
structure AnchoredAtom where
  source : Span
  role : String
  time : String
  deriving Repr, DecidableEq, BEq
inductive Expr where
  | top
  | atom (idx : Nat)
  | and (a b : Expr)
  | or (a b : Expr)
  | neg (a : Expr)
  deriving Repr
def meet (a b : Ev) : Ev := match a, b with
  | .n, _ | _, .n => .n
  | .y, .y => .y
  | _, _ => .u
def join (a b : Ev) : Ev := match a, b with
  | .y, _ | _, .y => .y
  | .n, .n => .n
  | _, _ => .u
def neg (a : Ev) : Ev := match a with
  | .y => .n | .u => .u | .n => .y
def eval (e : Expr) (lookup : Nat → Ev) : Ev := match e with
  | .top => .y
  | .atom i => lookup i
  | .and a b => meet (eval a lookup) (eval b lookup)
  | .or a b => join (eval a lookup) (eval b lookup)
  | .neg a => neg (eval a lookup)
structure Rule where
  clause : Nat
  reading : String
  atoms : List AnchoredAtom
  guardExpr : Expr
  kind : Kind
  headSpan : Span
  modal : String
  deriving Repr
def check (r : Rule) (observations : List Ev) (expected : Ev) : Bool :=
  eval r.guardExpr (fun i => observations[i]?.getD .u) == expected
/-- Output remains a typed rule result. It is not a function that writes into inputs. -/
def evidence (r : Rule) (observations : List Ev) : Kind × Ev :=
  (r.kind,eval r.guardExpr (fun i => observations[i]?.getD .u))
theorem missingNotNegative : neg .u = .u := rfl
theorem noRuleFactFromMissing : eval (.neg (.atom 0)) (fun _ => .u) = .u := rfl
#print axioms missingNotNegative
#print axioms noRuleFactFromMissing
end FTIR
