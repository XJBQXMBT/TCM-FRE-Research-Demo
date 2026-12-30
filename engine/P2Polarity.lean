import ScopeProof
open KernelPilot MathCore01
namespace P2Polarity

/-- Wrap an obligatory literal in arbitrary left/right conjunctions. -/
inductive Context where
  | hole
  | left (other : FTIR.Expr) (inner : Context)
  | right (inner : Context) (other : FTIR.Expr)

def plug (literal : FTIR.Expr) : Context → FTIR.Expr
  | .hole => literal
  | .left other inner => .and other (plug literal inner)
  | .right inner other => .and (plug literal inner) other

theorem parts (a b : Truth) (h : FTIR.meet a b = .y) : a = .y ∧ b = .y := by
  cases a <;> cases b <;> first | contradiction | decide

theorem required (c : Context) (e : FTIR.Expr) (v : Nat → Truth)
    (h : FTIR.eval (plug e c) v = .y) : FTIR.eval e v = .y := by
  induction c with
  | hole => exact h
  | left a inner ih => exact ih (parts (FTIR.eval a v) (FTIR.eval (plug e inner) v) h).2
  | right inner a ih => exact ih (parts (FTIR.eval (plug e inner) v) (FTIR.eval a v) h).1

theorem exclusive (a b : Context) (i j : Nat) (v w : Nat → Truth)
    (same : v i = w j)
    (h : FTIR.eval (plug (.atom i) a) v = .y) :
    FTIR.eval (plug (.neg (.atom j)) b) w ≠ .y := by
  intro hit
  have p : v i = .y := required a _ v h
  have n : FTIR.neg (w j) = .y := required b _ w hit
  rw [← same, p] at n
  contradiction

example : FTIR.eval (plug (.atom 0) .hole) (fun _ => .y) = .y ∧
    FTIR.eval (plug (.neg (.atom 0)) .hole) (fun _ => .n) = .y := by decide
example : FTIR.eval (.or (.neg (.atom 0)) .top) (fun _ => .y) = .y := by decide

#print axioms required
#print axioms exclusive
end P2Polarity
