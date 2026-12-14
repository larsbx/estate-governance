import Lean.Elab.Command
import Lean.Util.CollectAxioms
import InventoryVectors

open Lean Elab Command

elab "audit_inventory" : command => do
  let env ← getEnv
  let required : Array Name := #[
    ``InventoryFormal.accepted_edge,
    ``InventoryFormal.unknown_source_refused,
    ``InventoryFormal.unknown_target_refused,
    ``InventoryFormal.path_increases,
    ``InventoryFormal.cycle_refused,
    ``InventoryFormal.observation_invalidates_review,
    ``InventoryFormal.incomplete_not_ready,
    ``InventoryFormal.review_requires_current,
    ``InventoryFormal.step_preserves_authority,
    ``InventoryFormal.reachable_preserves_authority,
    ``InventoryFormal.step_preserves_review_safety,
    ``InventoryFormal.reachable_review_safe,
    ``InventoryVectors.components_certificate,
    ``InventoryVectors.tasks_certificate]
  for name in required do
    match env.find? name with
    | none => throwError "missing inventory theorem: {name}"
    | some info =>
      unless info.isTheorem do
        throwError "inventory obligation is not a theorem: {name}"
      let axioms ← collectAxioms name
      unless axioms.isEmpty do
        throwError "inventory theorem uses axioms: {name}: {axioms}"
  for (name, _) in env.constants.toList do
    if (`InventoryFormal).isPrefixOf name || (`InventoryVectors).isPrefixOf name then
      let axioms ← collectAxioms name
      for axiomName in axioms do
        unless axiomName == ``propext do
          throwError "inventory declaration contains unexpected axiom: {name}: {axiomName}"
  logInfo m!"Inventory axiom audit passed: {required.size} required theorems without axioms"

audit_inventory
