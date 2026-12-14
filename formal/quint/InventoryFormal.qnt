// A finite review/observation model. Identities abstract authenticated digests.
// An observation invalidates approval even if the ref has not changed.
module InventoryFormal {
  type State = { source: int, covered: bool, reviewed: int, authority: bool }
  var s: State
  pure def ready(st: State): bool = st.covered and st.reviewed == st.source
  action init = s' = { source: 0, covered: false, reviewed: -1, authority: false }
  action observe(source: int, covered: bool): bool = s' = {
    ...s, source: source, covered: covered, reviewed: -1
  }
  action review = all { s.covered, s' = { ...s, reviewed: s.source } }
  action idle = s' = s
  action step = any {
    observe(s.source, true),
    observe(s.source, false),
    all { s.source < 2, observe(s.source + 1, true) },
    all { s.source < 2, observe(s.source + 1, false) },
    review, idle,
  }
  val safety = (s.reviewed == -1 or ready(s)) and not(s.authority)
  run unknownHoldTest = init.expect(not(ready(s)) and safety)
  run observedNotReviewedTest = init.then(observe(0, true)).expect(not(ready(s)) and safety)
  run reviewedWitnessTest = init.then(observe(0, true)).then(review).expect(ready(s) and safety)
  run driftInvalidatesTest = init.then(observe(0, true)).then(review)
    .then(observe(1, true)).expect(not(ready(s)) and safety)
  run inaccessibleInvalidatesTest = init.then(observe(0, true)).then(review)
    .then(observe(0, false)).expect(not(ready(s)) and safety)
  run recoveryRequiresReviewTest = init.then(observe(0, true)).then(review)
    .then(observe(1, false)).then(observe(1, true)).expect(not(ready(s)) and safety)
    .then(review).expect(ready(s) and safety)
  action unsafeStep = s' = { ...s, reviewed: s.source }
}
