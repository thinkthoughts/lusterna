
/-! R02.2 and C4: the sets stored in the fixture's `.olean`, and relation D. -/
open R1
#eval show MetaM Unit from do
  let env ← getEnv
  let (st, _) := stored env
  let some i := env.header.moduleNames.idxOf? `Def | throwError "Def is missing"
  for c in env.header.moduleData[i]!.constNames do
    line "stored" [("name", toString c), ("axioms", match st.find? c with | some a => js a | none => Json.null),
      ("d", js (walk env depsD c)), ("lean", js ((← collectAxioms c).qsort Name.lt))]
