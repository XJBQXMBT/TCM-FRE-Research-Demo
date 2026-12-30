import V1Receipt
import V1Candidate
open Lean KernelPilot MathCore01
namespace V1Receipt

/-- The actual wire object has a resolved row. Any emitted code requires
    a successful positive rule application with an explicit formula modality. -/
theorem wireCandidate (p : Packet) (j : Json) (h : wire p = some j) :
    ∃ r status sc g v n t c, p.rules[0]? = some r ∧
      j = Json.mkObj [("rule",toJson r.id),("clause",toJson r.clause),
        ("cutoff",toJson p.scope.cutoff),("reply",answer (.ok
          [row r (r.slots.map (resolve p.scope r p.evidence)) status sc g v n t c]))] ∧
      ∀ code, c = some code →
        ∃ rule vs a, makeRule r = .ok rule ∧
          (r.slots.map (resolve p.scope r p.evidence)).mapM
            (fun s => s.state.mapError faultName) = .ok vs ∧
          applyRule rule vs = .ok a ∧ a.result = .y ∧
          ∃ f : FormulaId, f.code = code ∧
            (a.out = .normative .permits (.formula f) ∨
             a.out = .normative .prescribes (.formula f)) := by
  obtain ⟨_, r, payload, hr, he, hj⟩ := wireBound p j h
  subst j
  cases hm : makeRule r with
  | error err => simp [executeRule,hm,bind,Except.bind] at he
  | ok rule =>
    simp only [executeRule,hm,bind,Except.bind,pure,Except.pure] at he
    split at he
    · cases he
      exact ⟨r,_,_,_,_,_,_,_,hr,rfl,by intro code hc; contradiction⟩
    · split at he
      · contradiction
      · rename_i vs hv
        split at he
        · contradiction
        · rename_i a ha
          cases he
          refine ⟨r,_,_,_,_,_,_,_,hr,rfl,?_⟩
          intro code hc
          have app : applyRule rule vs = .ok a := by
            cases eq : applyRule rule vs <;> simp [eq,Except.mapError] at ha
            exact congrArg Except.ok ha
          exact ⟨rule,vs,a,hm,hv,app,(V1Candidate.exactCode _ _ _).mp hc⟩
#print axioms wireCandidate
end V1Receipt
