import Mathlib.Combinatorics.SimpleGraph.Clique

/-- The local rule used to verify a free set in the census. Every clique of
size at least two inside the set can be extended, so none is maximal. -/
theorem erdos151_free_set_certificate {V : Type*} (G : SimpleGraph V) (S : Set V)
    (triangleFree : ∀ ⦃a b c⦄, a ∈ S → b ∈ S → c ∈ S →
      G.Adj a b → G.Adj a c → ¬ G.Adj b c)
    (noLoneEdge : ∀ ⦃a b⦄, a ∈ S → b ∈ S → G.Adj a b →
      ∃ w, G.Adj w a ∧ G.Adj w b) :
    ∀ C : Set V, C ⊆ S → G.IsClique C → C.Nontrivial →
      ∃ w ∉ C, G.IsClique (insert w C) := by
  intro C hCS hC hsize
  obtain ⟨a, ha, b, hb, hab⟩ := hsize
  have edge := hC ha hb hab
  have pair : ∀ x ∈ C, x = a ∨ x = b := by
    intro x hx
    by_contra! h
    exact triangleFree (hCS ha) (hCS hb) (hCS hx) edge
      (hC ha hx h.1.symm) (hC hb hx h.2.symm)
  obtain ⟨w, hwa, hwb⟩ := noLoneEdge (hCS ha) (hCS hb) edge
  have hw : w ∉ C := by
    intro h
    rcases pair w h with rfl | rfl
    · exact hwa.ne rfl
    · exact hwb.ne rfl
  refine ⟨w, hw, hC.insert ?_⟩
  intro x hx _
  rcases pair x hx with rfl | rfl
  · exact hwa
  · exact hwb
