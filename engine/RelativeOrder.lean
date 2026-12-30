-- §104 的相对序号投影。前提为原始端点已通过解析和绑定。未形式验证 Python 解析。
namespace RelativeOrder
structure Point where
  axis : String
  rank : Nat
def before (a b : Point) : Prop := a.axis = b.axis ∧ a.rank < b.rank
def shift (f : String → Nat) (a : Point) : Point := {a with rank := a.rank + f a.axis}
theorem invariant (a b : Point) (f : String → Nat) :
    before (shift f a) (shift f b) ↔ before a b := by
  simp only [before,shift]
  constructor
  · rintro ⟨h,lt⟩
    rw [h] at lt
    exact ⟨h,Nat.lt_of_add_lt_add_right lt⟩
  · rintro ⟨h,lt⟩
    refine ⟨h,?_⟩
    rw [h]
    exact Nat.add_lt_add_right lt _
theorem chain {a b c : Point} (x : before a b) (y : before b c) : before a c :=
  ⟨x.1.trans y.1,Nat.lt_trans x.2 y.2⟩
theorem noReverse {a b : Point} (x : before a b) : ¬ before b a :=
  fun y => Nat.lt_irrefl _ (chain x y).2
#print axioms invariant
#print axioms chain
#print axioms noReverse
end RelativeOrder
namespace RelativeOrder
abbrev Edge := String × String
def single (xs : List Edge) (e : Edge) : Prop := e ∈ xs ∧ ∀ x ∈ xs, x = e
theorem repeated {xs : List Edge} {e : Edge} (he : e ∈ xs) (y : Edge) :
    single (e :: xs) y ↔ single xs y := by
  constructor
  · rintro ⟨h,f⟩
    exact ⟨(List.mem_cons.mp h).elim (fun eq => eq.symm ▸ he) id,
      fun x hx => f x (List.mem_cons_of_mem _ hx)⟩
  · rintro ⟨h,f⟩
    refine ⟨List.mem_cons_of_mem _ h,?_⟩
    intro x hx
    rcases List.mem_cons.mp hx with rfl | tail
    · exact f _ he
    · exact f _ tail
theorem different {xs : List Edge} {a b : Edge} (ha : a ∈ xs) (hb : b ∈ xs)
    (ne : a ≠ b) : ¬ ∃ y, single xs y := by
  rintro ⟨y,_,f⟩
  exact ne ((f a ha).trans (f b hb).symm)
theorem sameMembers {xs ys : List Edge} (h : xs.Perm ys) (y : Edge) :
    single xs y ↔ single ys y := by simp only [single,h.mem_iff]
#print axioms repeated
#print axioms different
#print axioms sameMembers
end RelativeOrder
namespace RelativeOrder
inductive Pick where
  | missing
  | found (e : Edge)
  | ambiguous
  deriving DecidableEq
def pick : List Edge → Pick
  | [] => .missing
  | a :: xs => if xs.all (· == a) then .found a else .ambiguous
theorem pickSpec (xs : List Edge) (y : Edge) : pick xs = .found y ↔ single xs y := by
  cases xs with
  | nil => simp [pick,single]
  | cons x xs =>
    constructor
    · intro h
      simp only [pick] at h
      split at h
      · rename_i ok
        cases h
        refine ⟨by simp,?_⟩
        intro z hz
        exact (List.mem_cons.mp hz).elim id (fun h => eq_of_beq (List.all_eq_true.mp ok z h))
      · contradiction
    · rintro ⟨_,f⟩
      have eq := f x (by simp)
      subst y
      have ok : xs.all (· == x) = true :=
        List.all_eq_true.mpr fun z hz => by simp [f z (List.mem_cons_of_mem _ hz)]
      simp [pick,ok]
theorem missingSpec (xs : List Edge) : pick xs = .missing ↔ xs = [] := by
  cases xs <;> simp [pick]
  split <;> simp
#print axioms pickSpec
#print axioms missingSpec
end RelativeOrder
namespace RelativeOrder
theorem ambiguousSpec (xs : List Edge) : pick xs = .ambiguous ↔
    ∃ a ∈ xs, ∃ b ∈ xs, a ≠ b := by
  constructor
  · intro h
    cases xs with
    | nil => contradiction
    | cons a xs =>
      refine ⟨a,by simp,?_⟩
      apply Classical.byContradiction
      intro no
      have u : single (a::xs) a :=
        ⟨by simp,fun b hb => (Classical.byContradiction fun ne => no ⟨b,hb,ne⟩ : a = b).symm⟩
      rw [(pickSpec _ _).mpr u] at h
      contradiction
  · rintro ⟨a,ha,b,hb,ne⟩
    cases hp : pick xs with
    | missing => rw [(missingSpec _).mp hp] at ha; contradiction
    | found y => exact False.elim (different ha hb ne ⟨y,(pickSpec _ _).mp hp⟩)
    | ambiguous => rfl
theorem pickPerm {xs ys : List Edge} (h : xs.Perm ys) : pick xs = pick ys := by
  symm
  cases hx : pick xs with
  | missing => exact (missingSpec _).mpr (by simpa [(missingSpec _).mp hx] using h.symm)
  | found e => exact (pickSpec _ _).mpr ((sameMembers h e).mp ((pickSpec _ _).mp hx))
  | ambiguous =>
    obtain ⟨a,ha,b,hb,ne⟩ := (ambiguousSpec _).mp hx
    exact (ambiguousSpec _).mpr ⟨a,h.mem_iff.mp ha,b,h.mem_iff.mp hb,ne⟩
#print axioms ambiguousSpec
#print axioms pickPerm
end RelativeOrder
namespace RelativeOrder
-- 在同一时轴、同一标签与范围内比较，不跨组。
abbrev Signed := Edge × Bool
def opposed (xs : List Signed) : Prop :=
  ∃ e, (e,true) ∈ xs ∧ (e,false) ∈ xs
def multiple (xs : List Signed) : Prop := pick (xs.map Prod.fst) = .ambiguous
def one : Edge := ("x","y")
def two : Edge := ("x","z")
theorem independence (m s : Bool) :
    ∃ xs : List Signed, (multiple xs ↔ m = true) ∧ (opposed xs ↔ s = true) := by
  cases m <;> cases s
  · exact ⟨[],by simp [multiple,pick,opposed]⟩
  · refine ⟨[(one,true),(one,false)],?_⟩
    simp [multiple,pick,opposed,one]
  · refine ⟨[(one,true),(two,true)],?_⟩
    simp [multiple,pick,opposed,one,two]
  · refine ⟨[(one,true),(one,false),(two,true)],?_⟩
    simp [multiple,pick,opposed,one,two]
#print axioms independence
end RelativeOrder
namespace RelativeOrder
def detect (xs : List Signed) : Bool :=
  xs.any fun x => x.2 && xs.contains (x.1,false)
theorem detectSpec (xs : List Signed) : detect xs = true ↔ opposed xs := by
  rw [detect,List.any_eq_true]
  constructor
  · rintro ⟨⟨e,b⟩,h,hb⟩
    simp only [Bool.and_eq_true,List.contains_iff] at hb
    exact ⟨e,hb.1 ▸ h,hb.2⟩
  · rintro ⟨e,x,y⟩
    exact ⟨(e,true),x,by simp [y]⟩
theorem detectPerm {xs ys : List Signed} (h : xs.Perm ys) :
    detect xs = detect ys := by
  apply Bool.eq_iff_iff.mpr
  simp only [detectSpec,opposed,h.mem_iff]
#print axioms detectSpec
#print axioms detectPerm
end RelativeOrder
