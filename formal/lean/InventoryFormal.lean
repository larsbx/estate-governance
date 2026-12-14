import Init

/-!
A finite rank certificate for the prerequisite DAG, not the feedback-interface
network. IDs have been explicitly indexed in predecessor-first order; the
Python name-to-index extraction and Git observation remain separate boundaries.
-/
namespace InventoryFormal

def check (size : Nat) (edges : List (Nat × Nat)) : Bool :=
  edges.all fun e => decide (e.1 < size) && decide (e.2 < size) && decide (e.1 < e.2)

private theorem and_true {a b : Bool} (h : (a && b) = true) : a = true ∧ b = true := by
  cases a <;> cases b <;> cases h <;> exact ⟨rfl, rfl⟩

theorem accepted_edge {size : Nat} {edges : List (Nat × Nat)}
    (h : check size edges = true) {a b : Nat} (mem : (a,b) ∈ edges) :
    a < size ∧ b < size ∧ a < b := by
  induction mem with
  | head tail =>
    have hx := and_true h
    have edgeOk := and_true hx.1
    have bounds := and_true edgeOk.1
    exact ⟨of_decide_eq_true bounds.1, of_decide_eq_true bounds.2, of_decide_eq_true edgeOk.2⟩
  | tail head mem ih =>
    exact ih (and_true h).2

theorem unknown_source_refused {size : Nat} {edges : List (Nat × Nat)}
    {a b : Nat} (mem : (a,b) ∈ edges) (unknown : size ≤ a) :
    check size edges ≠ true := by
  intro h
  exact Nat.not_lt_of_ge unknown (accepted_edge h mem).1

theorem unknown_target_refused {size : Nat} {edges : List (Nat × Nat)}
    {a b : Nat} (mem : (a,b) ∈ edges) (unknown : size ≤ b) :
    check size edges ≠ true := by
  intro h
  exact Nat.not_lt_of_ge unknown (accepted_edge h mem).2.1

/-- Nonempty paths only. -/
inductive Path (edges : List (Nat × Nat)) : Nat → Nat → Prop where
  | edge {a b} : (a,b) ∈ edges → Path edges a b
  | append {a b c} : Path edges a b → (b,c) ∈ edges → Path edges a c

theorem path_increases {size : Nat} {edges : List (Nat × Nat)}
    (h : check size edges = true) {a b : Nat} (p : Path edges a b) : a < b := by
  induction p with
  | edge mem => exact (accepted_edge h mem).2.2
  | append _ mem ih => exact Nat.lt_trans ih (accepted_edge h mem).2.2

theorem cycle_refused {size : Nat} {edges : List (Nat × Nat)} {v : Nat}
    (cycle : Path edges v v) : check size edges ≠ true := by
  intro h
  exact Nat.lt_irrefl v (path_increases h cycle)

/- Review is an abstract observation of a reviewed inventory. It grants no
   execution or domain authority; actual reviewer authentication is external. -/
structure ReviewState where
  source : Nat
  reviewed : Option Nat
  covered : Bool
  authority : Bool

def ready (s : ReviewState) : Prop :=
  s.covered = true ∧ s.reviewed = some s.source

def observe (s : ReviewState) (source : Nat) (covered : Bool) : ReviewState :=
  { s with source := source, covered := covered, reviewed := none }

def review (s : ReviewState) : ReviewState := { s with reviewed := some s.source }

inductive Step : ReviewState → ReviewState → Prop where
  | observation (s : ReviewState) (source : Nat) (covered : Bool) : Step s (observe s source covered)
  | reviewed (s : ReviewState) (complete : s.covered = true) : Step s (review s)
  | idle (s : ReviewState) : Step s s

inductive Reachable (start : ReviewState) : ReviewState → Prop where
  | init : Reachable start start
  | step {s t} : Reachable start s → Step s t → Reachable start t

theorem observation_invalidates_review (s : ReviewState) (src : Nat) (covered : Bool) :
    ¬ ready (observe s src covered) := by
  intro h
  cases h.2

theorem incomplete_not_ready (s : ReviewState) (h : s.covered = false) : ¬ ready s := by
  intro r
  have covered := r.1
  rw [h] at covered
  cases covered

theorem review_requires_current (s : ReviewState) (h : ready s) :
    s.reviewed = some s.source := h.2

theorem step_preserves_authority {s t : ReviewState} (h : Step s t) :
    t.authority = s.authority := by
  cases h <;> rfl

theorem reachable_preserves_authority {s t : ReviewState} (h : Reachable s t) :
    t.authority = s.authority := by
  induction h with
  | init => rfl
  | step _ st ih => exact (step_preserves_authority st).trans ih

def ReviewSafe (s : ReviewState) : Prop := s.reviewed = none ∨ ready s

theorem step_preserves_review_safety {s t : ReviewState} (h : Step s t)
    (safe : ReviewSafe s) : ReviewSafe t := by
  cases h with
  | observation => exact Or.inl rfl
  | reviewed complete => exact Or.inr ⟨complete, rfl⟩
  | idle => exact safe

theorem reachable_review_safe {s t : ReviewState} (initial : s.reviewed = none)
    (h : Reachable s t) : ReviewSafe t := by
  induction h with
  | init => exact Or.inl initial
  | step _ st ih => exact step_preserves_review_safety st ih

end InventoryFormal
