import CWLean.Spec
/-!
# A Boolean checker and its soundness proof

`popcount k x` counts the 1-bits among the low `k` bits by peeling off
`x % 2` and recursing on `x / 2`. It is structural recursion on `k`, so the
kernel can evaluate it, and all arithmetic is on `Nat` literals.
-/

namespace CW

def popcount : Nat → Nat → Nat
  | 0, _ => 0
  | k + 1, x => x % 2 + popcount k (x / 2)

/-- All words below `2^n` with weight `w`. -/
def wordsOK (n w : Nat) : List Nat → Bool
  | [] => true
  | x :: xs => (decide (x < 2 ^ n) && popcount n x == w) && wordsOK n w xs

/-- Every later word differs from `x` and is at distance `≥ d` from it. -/
def rowOK (n d x : Nat) : List Nat → Bool
  | [] => true
  | y :: ys => (x != y && decide (d ≤ popcount n (x ^^^ y))) && rowOK n d x ys

def pairsOK (n d : Nat) : List Nat → Bool
  | [] => true
  | x :: xs => rowOK n d x xs && pairsOK n d xs

def checkCW (n d w : Nat) (L : List Nat) : Bool :=
  wordsOK n w L && pairsOK n d L

/-! ## popcount agrees with the specification -/

theorem weight_succ (k x : Nat) : weight (k + 1) x = x % 2 + weight k (x / 2) := by
  unfold weight
  have h : ((fun i => x.testBit i) ∘ Nat.succ) = (fun i => (x / 2).testBit i) := by
    funext i
    simp [Function.comp, Nat.testBit_succ]
  rw [List.range_succ_eq_map, List.filter_cons, List.filter_map, h]
  rcases Nat.mod_two_eq_zero_or_one x with h0 | h1
  · have : x.testBit 0 = false := by simp [Nat.testBit_zero, h0]
    simp [this, h0]
  · have : x.testBit 0 = true := by simp [Nat.testBit_zero, h1]
    simp [this, h1]; omega

theorem popcount_eq_weight : ∀ (k x : Nat), popcount k x = weight k x
  | 0, x => by simp [popcount, weight]
  | k + 1, x => by rw [popcount, weight_succ, popcount_eq_weight k (x / 2)]

theorem weight_xor (n x y : Nat) : weight n (x ^^^ y) = dist n x y := by
  unfold weight dist
  congr 1
  apply List.filter_congr
  intro i _
  simp [Nat.testBit_xor]

theorem popcount_xor (n x y : Nat) : popcount n (x ^^^ y) = dist n x y := by
  rw [popcount_eq_weight, weight_xor]

/-! ## Soundness -/

theorem wordsOK_sound {n w : Nat} : ∀ {L : List Nat}, wordsOK n w L = true →
    ∀ x ∈ L, x < 2 ^ n ∧ weight n x = w
  | [], _ => by intro x hx; simp at hx
  | a :: t, h => by
    simp only [wordsOK, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at h
    intro x hx
    simp only [List.mem_cons] at hx
    rcases hx with rfl | hx
    · exact ⟨h.1.1, by rw [← popcount_eq_weight]; exact h.1.2⟩
    · exact wordsOK_sound h.2 x hx

theorem rowOK_sound {n d x : Nat} : ∀ {L : List Nat}, rowOK n d x L = true →
    ∀ y ∈ L, x ≠ y ∧ d ≤ dist n x y
  | [], _ => by intro y hy; simp at hy
  | a :: t, h => by
    simp only [rowOK, Bool.and_eq_true, decide_eq_true_eq, bne_iff_ne, ne_eq] at h
    intro y hy
    simp only [List.mem_cons] at hy
    rcases hy with rfl | hy
    · exact ⟨h.1.1, by rw [← popcount_xor]; exact h.1.2⟩
    · exact rowOK_sound h.2 y hy

theorem pairsOK_sound {n d : Nat} : ∀ {L : List Nat}, pairsOK n d L = true →
    L.Nodup ∧ L.Pairwise (fun x y => d ≤ dist n x y)
  | [], _ => ⟨List.nodup_nil, List.Pairwise.nil⟩
  | a :: t, h => by
    simp only [pairsOK, Bool.and_eq_true] at h
    have hr := rowOK_sound h.1
    have ih := pairsOK_sound h.2
    refine ⟨?_, ?_⟩
    · rw [List.nodup_cons]
      exact ⟨fun hm => (hr a hm).1 rfl, ih.1⟩
    · rw [List.pairwise_cons]
      exact ⟨fun y hy => (hr y hy).2, ih.2⟩

/-- **Soundness**: if the checker says `true`, the list is a valid code. -/
theorem checkCW_sound {n d w : Nat} {L : List Nat} (h : checkCW n d w L = true) :
    IsCWCode n d w L := by
  simp only [checkCW, Bool.and_eq_true] at h
  exact ⟨wordsOK_sound h.1, pairsOK_sound h.2⟩

end CW

/-! ## Row-by-row assembly (used by the kernel-only route) -/

namespace CW

theorem pairsOK_nil (n d : Nat) : pairsOK n d [] = true := rfl

theorem pairsOK_step {n d : Nat} {L : List Nat} {i : Nat} (hi : i < L.length)
    (hr : rowOK n d (L.getD i 0) (L.drop (i + 1)) = true)
    (hp : pairsOK n d (L.drop (i + 1)) = true) :
    pairsOK n d (L.drop i) = true := by
  rw [List.drop_eq_getElem_cons hi]
  have : L.getD i 0 = L[i] := by simp [List.getD_eq_getElem?_getD, List.getElem?_eq_getElem hi]
  simp only [pairsOK, Bool.and_eq_true]
  exact ⟨this ▸ hr, hp⟩

theorem checkCW_of_parts {n d w : Nat} {L : List Nat}
    (hw : wordsOK n w L = true) (hp : pairsOK n d (L.drop 0) = true) :
    checkCW n d w L = true := by
  simp only [checkCW, Bool.and_eq_true]; exact ⟨hw, by simpa using hp⟩

end CW
