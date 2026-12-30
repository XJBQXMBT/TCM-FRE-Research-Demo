import KernelPilot
open KernelPilot MathCore01
namespace V1Candidate
/-- 仅核对冻结内核的具名候选字段，不推断临床许可。 -/
theorem exactCode (t : Truth) (c : Conclusion) (code : String) :
    candidate? t c = some code ↔ t = .y ∧ ∃ f : FormulaId,
      f.code = code ∧ (c = .normative .permits (.formula f) ∨
                        c = .normative .prescribes (.formula f)) := by
  constructor
  · intro h
    unfold candidate? at h
    split at h
    · exact ⟨rfl, _, Option.some.inj h, Or.inl rfl⟩
    · exact ⟨rfl, _, Option.some.inj h, Or.inr rfl⟩
    · contradiction
  · rintro ⟨rfl,f,rfl,h | h⟩ <;> subst c <;> rfl
#print axioms exactCode
end V1Candidate
