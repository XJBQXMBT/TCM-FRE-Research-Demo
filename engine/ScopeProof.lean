import KernelPilot
open KernelPilot MathCore01
namespace ScopeProof
variable (q : ScopePacket) (r : RulePacket) (s : SlotPacket)
theorem excluded (xs ys : List EvidencePacket) (e : EvidencePacket)
    (h : fitsScope q r s e = false) :
    resolve q r (xs ++ e :: ys) s = resolve q r (xs ++ ys) s := by
  simp [resolve, List.filter_append, h]

theorem late (xs ys : List EvidencePacket) (e : EvidencePacket)
    (h : q.cutoff < e.visible) :
    resolve q r (xs ++ e :: ys) s = resolve q r (xs ++ ys) s := by
  apply excluded
  simp [fitsScope, Nat.not_le.mpr h]

theorem opposite (a b : Truth) (ha : FTIR.meet a b = .y) :
    ∀ c, FTIR.meet (FTIR.neg a) c ≠ .y := by
  intro c
  cases a <;> cases b <;> cases c <;> first | contradiction | decide
#print axioms excluded
#print axioms late
#print axioms opposite
end ScopeProof
namespace ScopeProof
theorem permuted (q : ScopePacket) (r : RulePacket) (s : SlotPacket)
    {xs ys : List EvidencePacket} (h : xs.Perm ys) :
    (resolve q r xs s).state = (resolve q r ys s).state := by
  have f := h.filter (fitsScope q r s)
  have p := (f.filter (fun e : EvidencePacket => e.state == "Y")).length_eq
  have n := (f.filter (fun e : EvidencePacket => e.state == "N")).length_eq
  have emp {α : Type} (l : List α) : l.isEmpty = decide (l.length = 0) := by cases l <;> simp
  simp only [resolve, project, emp, List.length_map, p, n]
#print axioms permuted
end ScopeProof
namespace ScopeProof
theorem receiptPerm (q : ScopePacket) (r : RulePacket) (s : SlotPacket)
    {xs ys : List EvidencePacket} (h : xs.Perm ys) :
    (resolve q r xs s).positiveIds.Perm (resolve q r ys s).positiveIds ∧
    (resolve q r xs s).negativeIds.Perm (resolve q r ys s).negativeIds := by
  have f := h.filter (fitsScope q r s)
  exact ⟨(f.filter (fun e : EvidencePacket => e.state == "Y")).map EvidencePacket.id,
         (f.filter (fun e : EvidencePacket => e.state == "N")).map EvidencePacket.id⟩
#print axioms receiptPerm
end ScopeProof
namespace ScopeProof
variable (q : ScopePacket) (r : RulePacket) (s : SlotPacket)
theorem traceIds (xs : List EvidencePacket) (id : String) :
    (id ∈ (resolve q r xs s).positiveIds ↔
      ∃ e ∈ xs, fitsScope q r s e = true ∧ e.state = "Y" ∧ e.id = id) ∧
    (id ∈ (resolve q r xs s).negativeIds ↔
      ∃ e ∈ xs, fitsScope q r s e = true ∧ e.state = "N" ∧ e.id = id) := by
  simp [resolve, List.mem_map, List.mem_filter, and_assoc, and_comm]
#print axioms traceIds
end ScopeProof
namespace ScopeProof
theorem noSharedId (q : ScopePacket) (r : RulePacket) (s : SlotPacket)
    (xs : List EvidencePacket)
    (coherent : ∀ a ∈ xs, ∀ b ∈ xs, a.id = b.id → a.state = b.state)
    (id : String) (pos : id ∈ (resolve q r xs s).positiveIds) :
    id ∉ (resolve q r xs s).negativeIds := by
  intro neg
  obtain ⟨a,ha,_,ya,ia⟩ := (traceIds q r s xs id).1.mp pos
  obtain ⟨b,hb,_,nb,ib⟩ := (traceIds q r s xs id).2.mp neg
  have impossible := ya.symm.trans ((coherent a ha b hb (ia.trans ib.symm)).trans nb)
  contradiction
#print axioms noSharedId
end ScopeProof
namespace ScopeProof
theorem sizeCheck (xs : List String) :
    xs.eraseDups.length ≤ xs.length ∧ (xs.eraseDups.length = xs.length → xs.Nodup) := by
  match xs with
  | [] => simp
  | x :: rest =>
    let p := fun b : String => !(b == x)
    have le := List.length_filter_le p rest
    have ih := sizeCheck (rest.filter p)
    rw [List.eraseDups_cons, List.length_cons, List.length_cons]
    change (rest.filter p).eraseDups.length + 1 ≤ _ ∧ ((rest.filter p).eraseDups.length + 1 = _ → _)
    constructor
    · omega
    intro h
    have eq : (rest.filter p).length = rest.length := by omega
    have all := List.length_filter_eq_length_iff.mp eq
    have same : rest.filter p = rest := List.filter_eq_self.mpr all
    have nd := ih.2 (by omega)
    rw [same] at nd
    exact List.nodup_cons.mpr ⟨fun hx => by simpa [p] using all x hx, nd⟩
termination_by xs.length
decreasing_by exact Nat.lt_succ_of_le (List.length_filter_le _ _)
#print axioms sizeCheck
end ScopeProof
namespace ScopeProof
theorem idFunctional (xs : List EvidencePacket) (h : (xs.map EvidencePacket.id).Nodup)
    (a : EvidencePacket) (ha : a ∈ xs) (b : EvidencePacket) (hb : b ∈ xs)
    (eq : a.id = b.id) : a = b := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    simp only [List.map_cons, List.nodup_cons] at h
    rcases List.mem_cons.mp ha with rfl | tailA
    · rcases List.mem_cons.mp hb with rfl | tailB
      · rfl
      · exact False.elim (h.1 (List.mem_map.mpr ⟨b,tailB,eq.symm⟩))
    · rcases List.mem_cons.mp hb with rfl | tailB
      · exact False.elim (h.1 (List.mem_map.mpr ⟨a,tailA,eq⟩))
      · exact ih h.2 tailA tailB

theorem checkedIds (q : ScopePacket) (r : RulePacket) (s : SlotPacket)
    (xs : List EvidencePacket) (h : unique (xs.map EvidencePacket.id) = true)
    (id : String) (pos : id ∈ (resolve q r xs s).positiveIds) :
    id ∉ (resolve q r xs s).negativeIds := by
  have nd := (sizeCheck _).2 (eq_of_beq h)
  exact noSharedId q r s xs (fun a ha b hb eq =>
    congrArg EvidencePacket.state (idFunctional xs nd a ha b hb eq)) id pos
#print axioms idFunctional
#print axioms checkedIds
end ScopeProof
namespace ScopeProof
theorem acceptedUnique (p : Packet) (out : List Lean.Json)
    (h : execute p = .ok out) : unique (p.evidence.map EvidencePacket.id) = true := by
  cases hu : unique (p.evidence.map EvidencePacket.id) with
  | true => rfl
  | false =>
    simp [execute, hu] at h
    contradiction

theorem acceptedDisjoint (p : Packet) (out : List Lean.Json)
    (h : execute p = .ok out) (r : RulePacket) (s : SlotPacket)
    (id : String) (pos : id ∈ (resolve p.scope r p.evidence s).positiveIds) :
    id ∉ (resolve p.scope r p.evidence s).negativeIds :=
  checkedIds _ _ _ _ (acceptedUnique p out h) id pos
#print axioms acceptedUnique
#print axioms acceptedDisjoint
end ScopeProof
namespace ScopeProof
theorem acceptedWitness (p : Packet) (out : List Lean.Json)
    (h : execute p = .ok out) (r : RulePacket) (s : SlotPacket)
    (id : String) (mem : id ∈ (resolve p.scope r p.evidence s).positiveIds ∨
                        id ∈ (resolve p.scope r p.evidence s).negativeIds) :
    ∃ e ∈ p.evidence, e.id = id ∧ fitsScope p.scope r s e = true ∧
      e.visible ≤ p.scope.cutoff ∧ e.at ≤ p.scope.at ∧
      ∀ b ∈ p.evidence, b.id = id → b = e := by
  have nd := (sizeCheck _).2 (eq_of_beq (acceptedUnique p out h))
  rw [(traceIds _ _ _ _ _).1, (traceIds _ _ _ _ _).2] at mem
  rcases mem with ⟨e,he,fit,_,eid⟩ | ⟨e,he,fit,_,eid⟩ <;>
    refine ⟨e,he,eid,fit,?_,?_,fun b hb bid =>
      idFunctional _ nd b hb e he (bid.trans eid.symm)⟩
  all_goals simp [fitsScope] at fit; first | exact fit.2.2 | exact fit.2.1
#print axioms acceptedWitness
end ScopeProof
namespace ScopeProof
open Lean
theorem ruleRow (q : ScopePacket) (r : RulePacket) (xs : List EvidencePacket)
    (j : Json) (h : executeRule q r xs = .ok j) :
    ∃ status scope guard result next target c,
      j = row r (r.slots.map (resolve q r xs)) status scope guard result next target c := by
  unfold executeRule at h
  cases hm : makeRule r with
  | error e => simp [hm] at h; contradiction
  | ok rule =>
    simp [hm, bind, Except.bind, pure, Except.pure] at h
    split at h
    · cases h
      exact ⟨_,_,_,_,_,_,_,rfl⟩
    · split at h
      · contradiction
      · split at h
        · contradiction
        · cases h
          exact ⟨_,_,_,_,_,_,_,rfl⟩
#print axioms ruleRow
end ScopeProof
namespace ScopeProof
open Lean
theorem mapOrigin {α β : Type} (f : α → Except String β) (xs : List α) (ys : List β)
    (h : xs.mapM f = .ok ys) (y : β) (hy : y ∈ ys) :
    ∃ x ∈ xs, f x = .ok y := by
  induction xs generalizing ys with
  | nil => simp [pure, Except.pure] at h; subst ys; contradiction
  | cons x xs ih =>
    rw [List.mapM_cons] at h
    cases hx : f x <;> cases ht : xs.mapM f <;>
      simp [hx, ht, bind, Except.bind, pure, Except.pure] at h
    subst ys
    rcases List.mem_cons.mp hy with rfl | tail
    · exact ⟨x, by simp, hx⟩
    · obtain ⟨z,hz,he⟩ := ih _ ht tail
      exact ⟨z,List.mem_cons_of_mem _ hz,he⟩
#print axioms mapOrigin
end ScopeProof
namespace ScopeProof
open Lean
theorem packetRows (p : Packet) (out : List Json) (h : execute p = .ok out)
    (j : Json) (hj : j ∈ out) :
    ∃ r ∈ p.rules, executeRule p.scope r p.evidence = .ok j ∧
      ∃ status scope guard result next target c,
        j = row r (r.slots.map (resolve p.scope r p.evidence)) status scope guard result next target c := by
  unfold execute at h
  dsimp only at h
  split at h
  · contradiction
  · obtain ⟨r,hr,he⟩ := mapOrigin (fun r => executeRule p.scope r p.evidence) p.rules out h j hj
    exact ⟨r,hr,he,ruleRow _ _ _ _ he⟩
#print axioms packetRows
end ScopeProof
namespace ScopeProof
open Lean
theorem mapPosition {α β : Type} (f : α → Except String β) (xs : List α) (ys : List β)
    (h : xs.mapM f = .ok ys) :
    xs.length = ys.length ∧ ∀ (i : Nat) x, xs[i]? = some x → ∃ y, ys[i]? = some y ∧ f x = .ok y := by
  induction xs generalizing ys with
  | nil => simp [pure, Except.pure] at h; subst ys; simp
  | cons x xs ih =>
    rw [List.mapM_cons] at h
    cases hx : f x <;> cases ht : xs.mapM f <;>
      simp [hx, ht, bind, Except.bind, pure, Except.pure] at h
    subst ys
    obtain ⟨len,pos⟩ := ih _ ht
    refine ⟨by simp [len],?_⟩
    intro i z hz
    cases i with
    | zero => simp at hz; subst z; exact ⟨_,rfl,hx⟩
    | succ i => exact pos i z hz

theorem packetPosition (p : Packet) (out : List Json) (h : execute p = .ok out) :
    p.rules.length = out.length ∧ ∀ (i : Nat) r, p.rules[i]? = some r →
      ∃ j, out[i]? = some j ∧ executeRule p.scope r p.evidence = .ok j := by
  unfold execute at h
  dsimp only at h
  split at h
  · contradiction
  · exact mapPosition (fun r => executeRule p.scope r p.evidence) _ _ h
#print axioms mapPosition
#print axioms packetPosition
end ScopeProof
namespace ScopeProof
open Lean
theorem positionWitness (p : Packet) (out : List Json) (h : execute p = .ok out)
    (i : Nat) (r : RulePacket) (hr : p.rules[i]? = some r) :
    ∃ j slots, out[i]? = some j ∧ executeRule p.scope r p.evidence = .ok j ∧
    (∃ status scope guard result next target c,
      j = row r slots status scope guard result next target c) ∧
    ∀ t ∈ slots, ∃ s ∈ r.slots, t = resolve p.scope r p.evidence s ∧
      ∀ id, id ∈ t.positiveIds ∨ id ∈ t.negativeIds →
        ∃ e ∈ p.evidence, e.id = id ∧ fitsScope p.scope r s e = true ∧
          e.visible ≤ p.scope.cutoff ∧ e.at ≤ p.scope.at ∧
          ∀ b ∈ p.evidence, b.id = id → b = e := by
  obtain ⟨j,hj,he⟩ := (packetPosition p out h).2 i r hr
  refine ⟨j,_,hj,he,ruleRow _ _ _ _ he,?_⟩
  intro t ht
  obtain ⟨s,hs,rfl⟩ := List.mem_map.mp ht
  exact ⟨s,hs,rfl,acceptedWitness p out h r s⟩
#print axioms positionWitness
end ScopeProof
namespace ScopeProof
open Lean
theorem contested (q : ScopePacket) (r : RulePacket) (xs : List EvidencePacket)
    (j : Json) (h : executeRule q r xs = .ok j)
    (t : Resolved) (hc : (r.slots.map (resolve q r xs)).find?
      (fun v => resolvedName v == "C") = some t) :
    j = row r (r.slots.map (resolve q r xs)) "conflict" none none
      (some "C") (some t.key) Json.null none := by
  cases hm : makeRule r <;> simp [executeRule,hm,hc,bind,Except.bind,pure,Except.pure] at h
  exact h.symm
#print axioms contested
end ScopeProof
namespace ScopeProof
open Lean
theorem rawConflict (q : ScopePacket) (r : RulePacket) (xs : List EvidencePacket)
    (s : SlotPacket) (hs : s ∈ r.slots)
    (a b : EvidencePacket) (ha : a ∈ xs) (hb : b ∈ xs)
    (fa : fitsScope q r s a = true) (fb : fitsScope q r s b = true)
    (ya : a.state = "Y") (nb : b.state = "N")
    (j : Json) (h : executeRule q r xs = .ok j) :
    ∃ t ∈ r.slots.map (resolve q r xs),
      j = row r (r.slots.map (resolve q r xs)) "conflict" none none
        (some "C") (some t.key) Json.null none := by
  have hp := (traceIds q r s xs a.id).1.mpr ⟨a,ha,fa,ya,rfl⟩
  have hn := (traceIds q r s xs b.id).2.mpr ⟨b,hb,fb,nb,rfl⟩
  have cc : resolvedName (resolve q r xs s) = "C" := by
    have p := List.isEmpty_eq_false_iff.mpr (List.ne_nil_of_mem hp)
    have n := List.isEmpty_eq_false_iff.mpr (List.ne_nil_of_mem hn)
    simp only [resolve] at p n
    simp only [resolvedName, resolve, project, List.isEmpty_map, p, n]
  cases hf : (r.slots.map (resolve q r xs)).find? (fun v => resolvedName v == "C") with
  | some t => exact ⟨t,List.mem_of_find?_eq_some hf,contested _ _ _ _ h _ hf⟩
  | none =>
    exact False.elim ((List.find?_eq_none.mp hf) _ (List.mem_map_of_mem hs) (by simp [cc]))
#print axioms rawConflict
end ScopeProof
namespace ScopeProof
open Lean
theorem nonPositive (q : ScopePacket) (r : RulePacket) (xs : List EvidencePacket)
    (j : Json) (h : executeRule q r xs = .ok j)
    (rule : ScopedRule) (hm : makeRule r = .ok rule)
    (vs : List Truth)
    (hv : (r.slots.map (resolve q r xs)).mapM (fun s => s.state.mapError faultName) = .ok vs)
    (a : _) (ha : applyRule rule vs = .ok a) (hn : a.result ≠ .y) :
    ∃ status scope guard result next,
      j = row r (r.slots.map (resolve q r xs)) status scope guard result next Json.null none := by
  have cn : candidate? a.result a.out = none := by
    cases he : a.result with
    | y => contradiction
    | n => exact noCandidateUnderNegative _
    | u => exact noCandidateUnderUnknown _
  have neg : (a.result == .y) = false := by cases he : a.result <;> first | rfl | contradiction
  have mapped : (applyRule rule vs).mapError faultName = .ok a := by rw [ha]; rfl
  simp only [executeRule,hm,hv,mapped,cn,neg,bind,Except.bind,pure,Except.pure] at h
  split at h <;> cases h <;> exact ⟨_,_,_,_,_,rfl⟩
#print axioms nonPositive
end ScopeProof
namespace ScopeProof
open Lean
theorem packetConflict (p : Packet) (out : List Json) (h : execute p = .ok out)
    (i : Nat) (r : RulePacket) (hr : p.rules[i]? = some r)
    (s : SlotPacket) (hs : s ∈ r.slots)
    (a b : EvidencePacket) (ha : a ∈ p.evidence) (hb : b ∈ p.evidence)
    (fa : fitsScope p.scope r s a = true) (fb : fitsScope p.scope r s b = true)
    (ya : a.state = "Y") (nb : b.state = "N") :
    a.id ≠ b.id ∧ ∃ t ∈ r.slots.map (resolve p.scope r p.evidence),
      out[i]? = some (row r (r.slots.map (resolve p.scope r p.evidence)) "conflict"
        none none (some "C") (some t.key) Json.null none) := by
  constructor
  · intro eq
    have nd := (sizeCheck _).2 (eq_of_beq (acceptedUnique p out h))
    have ab := idFunctional _ nd a ha b hb eq
    subst b
    rw [ya] at nb
    contradiction
  · obtain ⟨j,hj,he⟩ := (packetPosition p out h).2 i r hr
    obtain ⟨t,ht,eq⟩ := rawConflict _ _ _ _ hs _ _ ha hb fa fb ya nb j he
    exact ⟨t,ht,hj.trans (congrArg some eq)⟩
#print axioms packetConflict
end ScopeProof
namespace ScopeProof
theorem knownGate (v : Truth) :
    FTIR.join v (FTIR.neg v) = .y ↔ v ≠ .u := by cases v <;> decide

theorem refinement (e : FTIR.Expr) (a b : Nat → Truth)
    (h : ∀ i, infoLE (a i) (b i) = true) :
    infoLE (FTIR.eval e a) (FTIR.eval e b) = true := by
  induction e with
  | top => rfl
  | atom i => exact h i
  | and l r hl hr =>
    simpa [FTIR.eval,hl,hr] using minInfo (FTIR.eval l a) (FTIR.eval r a) (FTIR.eval l b) (FTIR.eval r b)
  | or l r hl hr =>
    simpa [FTIR.eval,hl,hr] using maxInfo (FTIR.eval l a) (FTIR.eval r a) (FTIR.eval l b) (FTIR.eval r b)
  | neg l hl =>
    simpa [FTIR.eval,hl] using negInfo (FTIR.eval l a) (FTIR.eval l b)
#print axioms knownGate
#print axioms refinement
end ScopeProof
namespace ScopeProof
theorem stableKnown (e : FTIR.Expr) (a b : Nat → Truth)
    (h : ∀ i, infoLE (a i) (b i) = true) (known : FTIR.eval e a ≠ .u) :
    FTIR.eval e a = FTIR.eval e b := by
  have ref := refinement e a b h
  cases ha : FTIR.eval e a <;> cases hb : FTIR.eval e b <;>
    simp [ha,hb,infoLE] at ref known ⊢ <;> contradiction
#print axioms stableKnown
end ScopeProof
