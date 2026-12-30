import ScopeProof
open Lean KernelPilot
namespace V1Receipt

structure Display where
  rule : String
  clause : Nat
  cutoff : Nat
  payload : Json

def issue (p : Packet) (i : Nat) : Option Display := do
  let r ← p.rules[i]?
  let rows ← (execute p).toOption
  let j ← rows[i]?
  return ⟨r.id, r.clause, p.scope.cutoff, j⟩

theorem bound (p : Packet) (i : Nat) (d : Display) (h : issue p i = some d) :
    ∃ r rows, p.rules[i]? = some r ∧ execute p = .ok rows ∧ rows[i]? = some d.payload ∧
      d.rule = r.id ∧ d.clause = r.clause ∧ d.cutoff = p.scope.cutoff ∧
      executeRule p.scope r p.evidence = .ok d.payload ∧
      ∃ slots, (∃ st sc g v n t c, d.payload = row r slots st sc g v n t c) ∧
        ∀ x ∈ slots, ∃ s ∈ r.slots, x = resolve p.scope r p.evidence s ∧
          ∀ id, id ∈ x.positiveIds ∨ id ∈ x.negativeIds →
            ∃ e ∈ p.evidence, e.id = id ∧ fitsScope p.scope r s e = true ∧
              e.visible ≤ d.cutoff ∧ e.at ≤ p.scope.at ∧
              ∀ b ∈ p.evidence, b.id = id → b = e := by
  cases hr : p.rules[i]? with
  | none => simp [issue, hr] at h
  | some r =>
    cases he : execute p with
    | error e => simp [issue, hr, he, Except.toOption] at h
    | ok rows =>
      obtain ⟨j, slots, hj, ha, hb, hc⟩ := ScopeProof.positionWitness p rows he i r hr
      simp [issue, hr, he, Except.toOption, hj] at h
      subst d
      exact ⟨r,rows,rfl,rfl,hj,rfl,rfl,rfl,ha,slots,hb,hc⟩

#print axioms bound
end V1Receipt


namespace V1Receipt
/-- 成功执行且规则索引有效，恰好对应一张确定的回执。无召回或外部认证主张。 -/
theorem issueIff (p : Packet) (i : Nat) :
    (∃ d, issue p i = some d ∧ ∀ other, issue p i = some other → other = d) ↔
    (∃ rows, execute p = .ok rows) ∧ i < p.rules.length := by
  constructor
  · rintro ⟨d, hd, _⟩
    obtain ⟨r, rows, hr, he, _⟩ := bound p i d hd
    exact ⟨⟨rows, he⟩, (List.getElem?_eq_some_iff.mp hr).choose⟩
  · rintro ⟨⟨rows, he⟩, hi⟩
    have hr : p.rules[i]? = some p.rules[i] := List.getElem?_eq_getElem hi
    obtain ⟨j, hj, _⟩ := (ScopeProof.packetPosition p rows he).2 i _ hr
    let d : Display := ⟨p.rules[i].id, p.rules[i].clause, p.scope.cutoff, j⟩
    have hd : issue p i = some d := by
      simp [issue,hr,he,Except.toOption,hj,d]
    exact ⟨d,hd,fun _ h => Option.some.inj (h.symm.trans hd)⟩
#print axioms issueIff
end V1Receipt

namespace V1Receipt
/-- 单规则适配器发给 Python 的实际 JSON 对象。 -/
def wire (p : Packet) : Option Json := do
  if p.rules.length ≠ 1 then none
  let d ← issue p 0
  return Json.mkObj [("rule",toJson d.rule),("clause",toJson d.clause),
    ("cutoff",toJson d.cutoff),("reply",answer (.ok [d.payload]))]

theorem wireBound (p : Packet) (j : Json) (h : wire p = some j) :
    p.rules.length = 1 ∧ ∃ r payload,
      p.rules[0]? = some r ∧ executeRule p.scope r p.evidence = .ok payload ∧
      j = Json.mkObj [("rule",toJson r.id),("clause",toJson r.clause),
        ("cutoff",toJson p.scope.cutoff),("reply",answer (.ok [payload]))] := by
  by_cases hl : p.rules.length = 1
  · cases hd : issue p 0 with
    | none => simp [wire, hl, hd] at h
    | some d =>
      obtain ⟨r, _, hr, _, _, hi, hc, ht, he, _⟩ := bound p 0 d hd
      refine ⟨hl, r, d.payload, hr, he, ?_⟩
      simp [wire, hl, hd, hi, hc, ht] at h
      exact h.symm
  · simp [wire, hl] at h
#print axioms wireBound
end V1Receipt
