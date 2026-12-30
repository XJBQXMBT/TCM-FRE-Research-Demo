import KernelPilot
open KernelPilot MathCore01
namespace V1Questions

/-- 返回的问题对应一个未知槽，至少一种明确补值能改变当前未定结果。 -/
theorem relevant (r : ScopedRule) (slots : List Resolved) (v : List Truth)
    (t : Truth) (key : String) (h : nextMissing r slots v t = some key) :
    t = .u ∧ ∃ s i, (s,i) ∈ slots.zipIdx ∧ s.key = key ∧ v[i]? = some .u ∧
      ∃ a ∈ [FTIR.Ev.y, FTIR.Ev.n], ∃ result : Applied,
        applyRule r (v.set i a) = .ok result ∧ result.result ≠ t := by
  unfold nextMissing at h
  split at h
  · contradiction
  next ht =>
    refine ⟨by cases t <;> first | rfl | contradiction | exact False.elim (ht (by decide)), ?_⟩
    obtain ⟨⟨s,i⟩,found,hkey⟩ := Option.map_eq_some_iff.mp h
    have test := List.find?_some found
    refine ⟨s,i,List.mem_of_find?_eq_some found,hkey,?_⟩
    dsimp only at test
    split at test
    · contradiction
    next hv =>
      refine ⟨by cases he : v[i]? with
        | none => rw [he] at hv; exact False.elim (hv (by decide))
        | some z => rw [he] at hv; cases z <;> first | rfl | exact False.elim (hv (by decide)), ?_⟩
      obtain ⟨a,ha,changed⟩ := List.any_eq_true.mp test
      refine ⟨a,ha,?_⟩
      split at changed
      next b hb => exact ⟨b,hb,by intro eq; rw [eq] at changed; cases t <;> contradiction⟩
      · contradiction

#print axioms relevant
end V1Questions

namespace V1Questions
/-- 在未知结果下没有追问，则任何单槽明确补值若成功，仍然未定。 -/
theorem stop (r : ScopedRule) (slots : List Resolved) (v : List Truth)
    (h : nextMissing r slots v .u = none)
    (s : Resolved) (i : Nat) (hs : (s,i) ∈ slots.zipIdx)
    (hv : v[i]? = some .u) (a : Truth) (ha : a ∈ [FTIR.Ev.y, FTIR.Ev.n])
    (b : Applied) (hb : applyRule r (v.set i a) = .ok b) :
    b.result = .u := by
  unfold nextMissing at h
  rw [if_neg (by decide)] at h
  have rejected := List.find?_eq_none.mp (Option.map_eq_none_iff.mp h) (s,i) hs
  dsimp only at rejected
  rw [hv,if_neg (by decide)] at rejected
  apply Decidable.byContradiction
  intro ne
  apply rejected
  apply List.any_eq_true.mpr
  refine ⟨a,ha,?_⟩
  rw [hb]
  dsimp only
  cases he : b.result <;> first | decide | exact False.elim (ne he)
#print axioms stop
end V1Questions
