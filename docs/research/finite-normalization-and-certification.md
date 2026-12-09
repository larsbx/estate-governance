# Certified finite normalization

- **Status:** advisory estate research methodology; not a new manifest contract,
  formal gate, domain admission rule, or theorem verdict
- **Document version:** 1.0
- **Recorded:** 2026-12-09
- **Scope:** mathematical research, finite-state verification, exact computation,
  and source-bound implementation correspondence across the estate

## Purpose and placement

Normalize a problem to a controlled finite representation, decide the resulting
claim, and independently check the evidence. Keep four operations distinct:
**finitization, normalization, decision, and certification**. A bounded result
does not establish an unbounded theorem without a justified lifting step.

This is a companion to the [v3 repository contract](../architecture/estate-repository-template-v3.md),
[formal evidence lifecycle](../formalization.md), and
[research literature protocol](periodic-literature-review-protocol.md).
Project-local definitions, assumptions, decision procedures, and proof obligations
remain in their owning repositories. This reference neither changes required
Lean/Quint lanes nor grants authority, certifies prior results, or implies
consumer adoption.

## 1. Mathematical objects

| Object | Role in a finite regime |
| --- | --- |
| Canonical form / normal form | Standard representation; canonical means one representative per declared equivalence class |
| Equivalence relation / congruence / quotient | Removes distinctions that are irrelevant to the claim; congruence preserves the specified operations |
| Orbit representative / fundamental domain | Reduces symmetry under an explicitly given group action |
| Invariant / complete invariant | Preserves a property; a complete invariant also separates equivalence classes |
| Basis / generating set / presentation | Encodes an object using generators, relations, or independent coordinates |
| Canonical ordering / canonical encoding | Deterministic comparison, indexing, witness choice, and serialization |
| Partition / residue class | Divides the domain into distinct cases with stated coverage |
| Finite abstraction / simulation / bisimulation | Represents states and behavior at an appropriate observational granularity |
| Graph, automaton, transition system | Represents legal moves, words, paths, or reachable states |
| Antichain / Pareto frontier | Retains incomparable or nondominated cases under a declared order |
| Constraint system / obstruction set | Encodes admissibility or impossibility as checkable conditions |
| Exact coefficient, matrix, tensor, or polynomial | Represents algebraic or combinatorial data without floating-point ambiguity |

A normal form need not be unique; distinguish canonicalization from merely reducing
or sorting an object. A finite presentation need not present a finite object or
have a decidable word problem.

## 2. Normalization methods

| Method | Typical target / conditions |
| --- | --- |
| Term rewriting; terminating confluent rewriting | Symbolic expressions and words; termination plus confluence gives unique normal forms |
| Knuth–Bendix completion | Attempts to complete a rewriting system; success/termination is not guaranteed |
| Gaussian elimination / reduced row echelon form | Linear algebra over a field; fixed column order |
| Smith / Hermite normal form | Integer matrices, module invariants, or lattice bases under specified conventions |
| Gröbner bases | Polynomial ideals under a fixed monomial order; reduced bases over a field give canonical ideal representations |
| CNF, DNF, algebraic normal form | Boolean predicates; ordinary CNF and DNF are not generally canonical |
| Reduced ordered binary decision diagrams | Boolean functions with a fixed variable ordering |
| Automaton minimization | Regular languages; canonical minimal deterministic acceptor up to isomorphism |
| Graph canonization | Graph equivalence under the specified relabeling |
| Symmetry reduction / orbit enumeration | Group actions preserving the selected property and legal transitions |
| State deduplication / bisimulation reduction | Equivalent continuation states under the specified observations |
| Dominance elimination | Resource-constrained or multicriteria search, with a continuation-safe order |
| Exact sorting, hashing, serialization | Reproducible enumeration; hashing alone does not prove mathematical equivalence |

## 3. Finitization methods

A *finite regime* may be an intrinsically finite domain, a bounded subset of an
infinite domain, a finite quotient, or a finite abstraction. Record which one is
being used. Possible reductions include:

- bounded enumeration, finite truncation, and bounded complexity measures;
- small-model, finite-witness, cutoff, and finite-obstruction theorems;
- finite-index congruences, modular/residue reductions, and finite-field models;
- symmetry quotients, filtration, finite-state abstraction, and finite-dimensional
  reduction with finite coefficient ranges where needed;
- periodicity, eventual periodicity, and reduction to finitely many recurrent classes;
- finite partitions of parameter space with proved coverage and boundary conditions;
- well-quasi-orders and finite bases under their applicable hypotheses;
- compactness arguments supplying a justified finite reduction;
- induction or descent reducing a problem to a finite checked base regime.

None of these names by itself proves finiteness. Finite dimension over an infinite
field, a finite description of a transition system, and a finite time sample may
all describe infinite domains. State the actual finite carrier or certified bound
and any exclusions.

## 4. Decision and discovery methods

| Method | Typical role |
| --- | --- |
| Exhaustive enumeration | Decides a finite quantified claim once domain coverage is proved |
| BFS / DFS / dynamic programming | Reachability, shortest witnesses, recursive finite problems |
| Fixed-point computation / SCC decomposition | Closure, cycles, recurrence, and graph reachability |
| SAT / SMT | Boolean or background-theory constraints; distinguish SAT, UNSAT, unknown, and errors |
| Constraint programming / integer programming | Discrete feasibility and optimization; distinguish feasible, optimal, infeasible, and unresolved |
| Model checking | Finite-state properties under declared bounds, semantics, and fairness assumptions |
| Computational algebra | Exact identities, elimination, and equation systems |
| Exact integer, rational, finite-field arithmetic | Exact coefficients, comparisons, geometry, and algebra |
| Certified interval arithmetic | Rigorous enclosures with outward rounding and stated error bounds |
| Random or heuristic search | Candidate discovery only unless supplemented with sufficient checked evidence |

## 5. Certificates and proof objects

| Certificate | Establishes when checked under the stated assumptions |
| --- | --- |
| Witness / counterexample | Existence / refutation of a universal claim |
| SAT assignment | A satisfying assignment for the exact encoded instance |
| Resolution / DRAT / LRAT proof | Unsatisfiability of a propositional encoding |
| Farkas certificate | Infeasibility of a suitable linear system |
| Nullstellensatz certificate | Polynomial inconsistency when the identity and field interpretation justify it |
| Sum-of-squares certificate | Polynomial nonnegativity under the specified domain and multiplier conditions |
| Ranking function / descent measure | Termination or progress under proved well-foundedness and decrease |
| Inductive invariant | Initiation and preservation, plus sufficiency for the claimed safety property |
| Reachability trace / path witness | A legal sequence from an admitted start |
| Bisimulation / simulation witness | The stated behavioral correspondence |
| Canonicalization / equivalence certificate | Preservation and, where claimed, uniqueness of the normalized form |
| Exhaustiveness / closure certificate | Full coverage of a finite carrier, transition relation, or enumerated catalogue |
| Optimality / Pareto certificate | A feasible solution and a checked bound, or complete nondominated frontier, as claimed |
| Obstruction certificate | Failure of a necessary condition or inconsistency of the stated construction |
| Translation / correspondence certificate | Preservation of claim-relevant semantics between representations |
| Formal proof term | Kernel-checkable derivation in its declared logic, with visible hypotheses and axiom dependencies |

Certificates must bind to the exact instance and claimed semantics. A digest
binds bytes under its cryptographic assumptions; it is not a certificate of
mathematical correctness. A solver exit code, search transcript, catalogue count,
or unverified generated proof is not sufficient evidence of all these claims.

## 6. Soundness and completeness obligations

Let D be the original domain, F the finite regime, N a normalization map on
the applicable part of D, and ~ the declared equivalence relation. Adapt these
obligations to the claim rather than asserting them when they are absent.

| Obligation | Required justification |
| --- | --- |
| Finite coverage | Every relevant original case is represented, or the result is explicitly bounded |
| Well-definedness / totality | N is defined on all declared inputs; exceptional inputs are handled explicitly |
| Semantic preservation | Normalization preserves the predicate, operation, or observation under investigation |
| Representative existence | Every relevant equivalence class has an admitted representative |
| Representative uniqueness | If canonicality is claimed, equivalent inputs normalize identically and unequal classes do not collapse |
| Idempotence | Re-normalization changes no already-normalized representative |
| Termination and confluence | Needed for the applicable rewriting-based canonicality argument |
| Initial and transition closure | Initial states and every legal successor are covered by the enumeration or abstraction |
| Continuation preservation | Equivalent states admit matching relevant future behavior, including costs/resources if used in pruning |
| Dominance preservation | Pruning cannot discard a continuation that would improve the claimed optimum/frontier |
| Witness recovery | A representative or abstract witness lifts to a valid concrete witness where required |
| Decision correspondence | The encoding answers the intended claim in the required implication direction(s) |
| Checker soundness | Accepting a certificate implies the precise claim for its exact input |
| Checker completeness | If claimed, all true claims in the specified class admit accepted certificates |
| Formal lifting | The finite result implies the original theorem under explicit hypotheses |
| Runtime correspondence | The implementation and formal definitions agree on the stated scope, or the missing proof is recorded |

For a complete canonical quotient, the key law is
`N(x) = N(y) iff x ~ y` on its declared domain; semantic preservation is
a separate obligation. For a reachability quotient, agreement at the current
state is insufficient if the continuations differ. For multiobjective search,
comparing only present scores is insufficient unless future cost and feasibility
are preserved. If optimality depends on a tie-breaker, specify it and prove that
the representative selection preserves it (for example, shortest then
lexicographically least witnesses).

## 7. Research workflow and evidence

1. **Specify** the source claim, domain, quantifiers, assumptions, and exclusions.
2. **Reduce** to a finite carrier, bound, quotient, or abstraction, documenting
   exactly what is and is not covered.
3. **Normalize** with an explicit equivalence, canonical encoding, and any
   continuation or dominance conditions.
4. **Decide or search** with exact arithmetic or certified enclosures. Retain
   solver status and distinguish infeasibility from infrastructure failure.
5. **Produce** machine-readable witnesses, proof objects, or certificates.
6. **Replay independently** against the original encoded instance; check
   witness lifting, completeness and negative controls as applicable.
7. **Formalize and lift** via the owning repository's scoped Lean obligations
   and Quint checks where applicable under the adopted estate contract. Record
   whether the connection is proved, differential-tested, reviewed, or open.
8. **Publish or admit only through the owning boundary** and retain open gaps.

For a reusable evidence record, retain:

- original theorem/claim ID, quantifiers, hypotheses, domain, and exact source
  revision or content manifest;
- carrier encoding, parameter ranges, depth/horizon, coverage theorem or
  bounded-only status, equivalence, transition relation, and normalization version;
- procedure/checker identity and toolchains, commands, options, seeds, arithmetic
  conventions, certificate schema, hashes, counts, and exact outcome;
- independent replay evidence, formal theorem names, axiom audit, model bounds,
  and implementation/translation correspondence level;
- omission, substitution, duplication, stale-source, malformed-input, and
  out-of-domain controls as appropriate; ensure expected rejection is not simply a
  missing executable, parse error, timeout, or unrelated failure;
- unresolved cases, hypotheses/assumptions, source access gaps, and the next
  proof obligations. Preserve negative results and counterexamples.

Use precise outcome labels: **proved theorem**, **certified finite result**,
**exhaustive bounded result**, **bounded model-checking result** (state whether exhaustive),
**bounded sampled evidence**, **conditional result**, **candidate witness**, **heuristic/empirical evidence**,
or **unresolved/infrastructure failure**, with the actual claim and scope.
These are descriptive distinctions, not new manifest fields or authority levels.
A count or checksum is a useful substitution/omission control, not itself a
completeness argument.

## 8. Illustrative research applications

| Program | Applicable methods (examples, not verified coverage claims) |
| --- | --- |
| Pisot substitution research | Reduced words, periodic orbit classes, exact spectral/ordered tensor identities, finite obstruction searches, uniform lifting |
| Fujimoto origami research | Rational geometry, symmetry classes, SAT/UNSAT certificates, canonical shortest recipe catalogues, continuation-safe state keys, Pareto verification |
| Islamic deontic algebra | Finite posets/lattices, order ideals, monotone interpretations, equivariant quotients, exact counting |
| Traffic theory | Cyclic symmetry, finite transition graphs, reachability and invariant witnesses, interval packing, general bounds |
| Biz-kit / Spruce-goose | Source-bound transition systems, inductive invariants, trace refinement, model checking, signed-boundary and correspondence evidence |
| Finite-math and homelab work | Finite-field algebra, matrix and tensor normal forms, exact enumeration, independently replayable certificates |

These examples are a menu for selecting techniques, not a statement that any
listed project has already established a cutoff, completeness, or correctness.
The estate-level methodology belongs here; program-specific proof artefacts,
checker implementations, and experiments belong with the source program.

**Central rule:** certified finite normalization is strongest when a finite
reduction, semantically sound representation, exact decision, independently
checked certificate, and a proved lifting theorem form one explicit chain.
When a link is absent, report only the result justified by the completed links.
