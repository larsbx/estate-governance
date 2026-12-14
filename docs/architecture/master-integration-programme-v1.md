# Master integration programme v1

The authoritative **planning** contract is
[`policy/integration/programme.json`](../../policy/integration/programme.json).
It has three distinct relationships: component contract prerequisites (a DAG,
not current code imports), target producer/consumer interfaces (feedback
loops allowed), and milestone predecessors (a DAG). Each has stable IDs.
An edge does not delegate authority. `legacy_spruce` is the Elixir task writer
subject to migration; `spruce_worker` is the newer Goose worker pool.
External transport, infrastructure and publication remain explicit nodes.

The generated schema-2 [blueprint](../../policy/integration/blueprint.json)
uses one workflow to preserve the entire milestone DAG. It binds exact
programme and evidence-protocol bytes and SOP digest; TaskCore's ordinary
readiness contract binds the adopted manifest itself, enforcing the existing
predecessor, custody, SOP and review gates. The source identity is the reviewed
Git commit, tree, path and manifest digest. Do not use latest mutable main
as an implicit pin. A project owner, reviewers, grants and signed adoption
are required; the checked-in blueprint is not a live TaskCore project.

## Formal verification and acceptance roadmap

Programme checks are the detailed reviewable work specifications, not
completed theorems. Each milestone has four necessary DoD criteria: Lean
(unbounded claim under stated assumptions), Quint (model invariant and
adversarial traces), implementation correspondence (actual runtime, controls,
source-bound evidence) and independent scoped review. The graph defines
the order:

| Milestones | Existing foundation | New obligations |
|---|---|---|
| inventory, evidence | estate v3, EstateFormal (both current lanes, authority preservation) | graph DAG and expected-set completeness; exact identity, signer, artifact and predecessor-receipt correspondence |
| induction, source | BizKit I0–I6, Graft pilot | source-bound cross-repo semantic links and reviewed publication; no transfer of proof authority |
| worker, agent | standalone SpruceGoose, AgentCore, TaskCore, AgentOpsStore | per-attempt identity, crash and cancellation boundaries, lease/external-effect correspondence |
| ci | estate G7–G11 and DevGate P0 | authenticated provider observations, complete dependency coverage and selective/full replay, required status migration only by review |
| cutover | existing retirement checklist | full field parity, archive, writer fence and replay |
| release, deployment | estate BKS1–BKS6 and Ship fixture control | admitted Keel inputs, exact release and target, revocation, rollback and independent live observation |
| vertical, rollout | all above | composed end-to-end isolated acceptance and separate reviewed adoption/retirements |

F1–F6/G1–G11 and BKS1–BKS6 are not implicitly closed. Source of truth for an
existing obligation remains its own repository and linked issue. Update
programme, blueprint and consumer pin together after review; any new binding
invalidates stale expected evidence. A historical retained run keeps its
adopted revision; do not rewrite its ledger history.

## Evidence and checks

The [evidence protocol](../../policy/integration/evidence-protocol.md) defines
a full exact request and receipt. The Python validator checks schema,
dependency closure, generated blueprint determinism and structural receipt
completeness against an operator-approved expected set. Passing receipts
remain unverified candidates; the validator has no key, network, ledger or
execution access. It is not a cryptographic verifier or domain admission port.
Independent authenticator, artifact custody and actual runtime/Lean/Quint
correspondence are new milestone work, not existing proofs of this validator.

Local validation:
```sh
python kernel/integration_programme.py
PYTHONPATH=kernel python -m unittest discover -s tests -p test_integration_programme.py -v
python -m pytest
```
Generate only after an intentional reviewed programme/SOP/schema change:
`python kernel/integration_programme.py --write-blueprint`.
The existing formal execution gate remains unchanged and separately checks
its abstract formal-evidence lifecycle; green checks never mark milestones
complete. Consumer tests must load the exact retained bytes through
TaskCore and compare the resulting task predecessor graph; runtime admission,
signature verification and deployment remain separate.
