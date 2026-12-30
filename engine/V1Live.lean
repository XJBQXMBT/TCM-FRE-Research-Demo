import Std

namespace V1Live

/-- Number of records and unanswered current signatures at an accepted turn. -/
structure Frame where
  records : Nat
  unanswered : Nat

def step (a b : Frame) : Prop :=
  b.records ≤ 120 ∧
  (a.records < b.records ∨
    (a.records = b.records ∧ b.unanswered < a.unanswered))

theorem finiteProgress (f : Nat → Frame) (h : ∀ i, step (f i) (f (i+1))) : False := by
  have stop (fuel : Nat) (n : Nat) (hf : 120 - (f n).records = fuel) : False := by
    induction fuel using Nat.strongRecOn generalizing n with
    | ind fuel outer =>
      generalize hu : (f n).unanswered = u
      induction u using Nat.strongRecOn generalizing n with
      | ind u inner =>
        obtain ⟨cap, inc | ⟨eq, dec⟩⟩ := h n
        · exact outer (120 - (f (n+1)).records) (by omega) (n+1) rfl
        · exact inner (f (n+1)).unanswered (by omega) (n+1) (by omega) rfl
  exact stop _ 0 rfl

#print axioms finiteProgress
end V1Live
