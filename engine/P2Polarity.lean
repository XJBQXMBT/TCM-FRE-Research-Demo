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

namespace P2Polarity
variable (q : ScopePacket) (r t : RulePacket) (s u : SlotPacket)
    (xs ys : List EvidencePacket)

theorem sameProjection
    (pos : (resolve q r xs s).positiveIds.Perm (resolve q t ys u).positiveIds)
    (neg : (resolve q r xs s).negativeIds.Perm (resolve q t ys u).negativeIds) :
    (resolve q r xs s).state = (resolve q t ys u).state := by
  have emp {α : Type} (l : List α) : l.isEmpty = decide (l.length = 0) := by cases l <;> simp
  have p := pos.length_eq
  have n := neg.length_eq
  simp only [resolve, List.length_map] at p n
  simp only [resolve, project, emp, List.length_map, p, n]

theorem receiptExclusive
    (pos : (resolve q r xs s).positiveIds.Perm (resolve q t ys u).positiveIds)
    (neg : (resolve q r xs s).negativeIds.Perm (resolve q t ys u).negativeIds)
    (a b : Context) (i j : Nat) (v w : Nat → Truth)
    (left : (resolve q r xs s).state = .ok (v i))
    (right : (resolve q t ys u).state = .ok (w j))
    (h : FTIR.eval (plug (.atom i) a) v = .y) :
    FTIR.eval (plug (.neg (.atom j)) b) w ≠ .y := by
  have eq := sameProjection q r t s u xs ys pos neg
  rw [left,right] at eq
  exact exclusive a b i j v w (Except.ok.inj eq) h

#print axioms sameProjection
#print axioms receiptExclusive
end P2Polarity
