# Optional Estate V3 formal correspondence profile (v1)

Status: proposed, additive profile; no existing consumer is adopted or repinned
by this change. The standalone **formal-link** implementation generalizes
Biz-kit's source-pinned I0–I6 module-induction workflow. Estate Governance owns
the normative profile; formal-link supplies reproducible verification evidence.
Neither a declared link nor a successful evidence run changes domain authority.

## Installation and adoption

1. Inspect an existing clean checkout without executing it. Produce a
   review-bound onboarding plan for its declared boundaries, existing models,
   contract tests and actual implementation paths.
2. Review and apply only the new correspondence decision/manifest files.
   I0 candidates have `reviewed = false`; do not promote historical stages.
3. Bind rules, model scope, toolchain, projection, traces, runtime adapters,
   witnesses and semantic negative controls; run the repository's original V3
   Lean and Quint gates as well as the standalone correspondence gates.
4. In a reviewed adoption change pin the standalone framework commit and its
   canonical executable Python-source digest (as defined by the framework).
   The CI installation must verify that digest before executing it. Preserve
   the existing governance auditor pin and formal gates until explicitly revised.

The following is a *commented shape*, not a valid or adopted configuration:
```toml
# [[dep]]
# id = "formal-link"
# rev = "<exact 40-hex framework commit>"
# pin = "sha256:<verified executable-package digest>"
#
# [formalization.correspondence]
# schema = "estate.formal-correspondence.v1"
# profile = "formal-link.manifest.v1"
# manifest = "formal/correspondence/manifest.json"
# gate = "tools/check_correspondence.py"
# mode = "candidate"
# framework_rev = "<same exact commit>"
# framework_pin = "sha256:<same digest>"
```

The profile is optional. Candidate mode declares an integration being prepared,
not completed evidence. Enforced mode requires every link to be reviewed with
at least I3 declared, every formal implementation path to be mapped, and
complete explicit maps for V3's required Lean and Quint obligation inventories:

```toml
# [formalization.correspondence.lean_links]
# "Example.reachable" = "module.rule"  # named theorem, witness or control; I6
# [formalization.correspondence.quint_links]
# "safe" = "module.rule"                # named property in declared Quint model
```

The auditor checks schema, immutable dependency pin equality, repository
identity, owned artifacts and inventory alignment. It does **not** import
formal-link, execute consumer code, authenticate a receipt, inspect an actual
CI run, or assert model-to-code refinement. It rejects incomplete mappings
rather than silently treating a draft or unrelated proof as full correspondence.
The original v3 gate still checks both formal lanes. A consumer's CI must wire
and actually execute the extra declared gate at the current revision and retain
its exact receipts; static audit alone is not sufficient for either lane.

## Context and reuse

A receipt must retain repository and source revision/bytes, governing policy,
claim/model/adapter/trace profile, proof statements, declared finite bounds and
tool identities; changing any requires rechecking or a separately proved
transport theorem. A projection of runtime state may be appropriate for
differential replay but does not justify projection of the evidence scope.
Source identity, conditional model validity, execution evidence, contextual
admission and authority remain distinct.

## Migration boundary

No mass adoption, pin bump, registry update or stage promotion is implied.
Legacy V2 and V3 declarations without this optional section retain their
existing semantics. No public release or hosted workflow run is claimed by
this proposal. The standalone product must obtain its own scoped Lean and
Quint evidence under V3.
