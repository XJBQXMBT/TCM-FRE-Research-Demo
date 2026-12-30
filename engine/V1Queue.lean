import Std
namespace V1Queue

def pending (seen : List Nat) : List Nat → List Nat
  | [] => []
  | x :: xs => if x ∈ seen then pending seen xs else x :: pending (x :: seen) xs

theorem covers (seen xs : List Nat) (k : Nat) :
    k ∈ pending seen xs ↔ k ∈ xs ∧ k ∉ seen := by
  induction xs generalizing seen with
  | nil => simp [pending]
  | cons x xs ih =>
    rw [pending]
    split
    · rename_i h
      rw [ih, List.mem_cons]
      by_cases e : k = x
      · subst k; simp [h]
      · simp [e]
    · rename_i h
      rw [List.mem_cons, ih, List.mem_cons, List.mem_cons]
      by_cases e : k = x
      · subst k; simp [h]
      · simp [e]

theorem bounded (seen xs : List Nat) :
    (pending seen xs).Nodup ∧ (pending seen xs).length ≤ xs.length := by
  induction xs generalizing seen with
  | nil => simp [pending]
  | cons x xs ih =>
    rw [pending]
    split
    · exact ⟨(ih seen).1, Nat.le.step (ih seen).2⟩
    · rw [List.nodup_cons]
      exact ⟨⟨by simp [covers], (ih (x :: seen)).1⟩, Nat.succ_le_succ (ih (x :: seen)).2⟩

#print axioms covers
#print axioms bounded
end V1Queue
namespace V1Queue
def replay (seen : List Nat) : List (List Nat) → List Nat
  | [] => seen
  | xs :: rest => replay (seen ++ pending seen xs) rest

theorem replayBound (seen : List Nat) (frames : List (List Nat)) (h : seen.Nodup) :
    (replay seen frames).Nodup ∧
    (replay seen frames).length ≤ seen.length + frames.flatten.length := by
  induction frames generalizing seen with
  | nil => simpa [replay] using h
  | cons xs rest ih =>
    have step : (seen ++ pending seen xs).Nodup := by
      refine List.nodup_append.mpr ⟨h,(bounded seen xs).1,?_⟩
      intro a ha b hb eq
      exact ((covers seen xs b).mp hb).2 (eq ▸ ha)
    rw [replay]
    refine ⟨(ih _ step).1, Nat.le_trans (ih _ step).2 ?_⟩
    simp only [List.flatten_cons, List.length_append]
    have limit := (bounded seen xs).2
    omega
#print axioms replayBound
end V1Queue
