-- 共享子式查表的组合正确性。环境可为任意证据状态类型。
namespace Graph
inductive Expr where
  | atom (key : Nat)
  | neg (x : Expr)
  | both (x y : Expr)
  | either (x y : Expr)
  deriving DecidableEq

variable {V : Type} (obs : Nat → V) (neg : V → V) (both either : V → V → V)

def eval : Expr → V
  | .atom k => obs k
  | .neg x => neg (eval x)
  | .both x y => both (eval x) (eval y)
  | .either x y => either (eval x) (eval y)

def shared (cache : Expr → Option V) : Expr → V
  | .atom k => (cache (.atom k)).getD (obs k)
  | .neg x => (cache (.neg x)).getD (neg (shared cache x))
  | .both x y => (cache (.both x y)).getD (both (shared cache x) (shared cache y))
  | .either x y => (cache (.either x y)).getD (either (shared cache x) (shared cache y))

theorem faithful (cache : Expr → Option V)
    (ok : ∀ e v, cache e = some v → v = eval obs neg both either e)
    (e : Expr) :
    shared obs neg both either cache e = eval obs neg both either e := by
  have get (a : Expr) : (cache a).getD (eval obs neg both either a) =
      eval obs neg both either a := by
    cases h : cache a with
    | none => rfl
    | some v => exact ok a v h
  induction e with
  | atom k => exact get (.atom k)
  | neg x ih => rw [shared, ih]; exact get (.neg x)
  | both x y ix iy => rw [shared, ix, iy]; exact get (.both x y)
  | either x y ix iy => rw [shared, ix, iy]; exact get (.either x y)

#print axioms faithful
end Graph
