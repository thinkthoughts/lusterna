
/-! R03.3: reports each synthetic case under D, the 001A traversal, reverse reachability and Lean. -/
open R1
#eval show MetaM Unit from do
  let env ← getEnv
  let gD := mkGraph env depsD
  let gS := mkGraph env depsStudy
  for c in [`c_type, `c_proof, `c_opaque, `C, `C.rec, `MA, `MB, `N, `c_propext, `c_free, `c_text, `c_quot, `U1, `U2] do
    line "case" [("name", toString c), ("d_walk", js (walk env depsD c)), ("d_reach", js (gD.sets c)),
      ("study_walk", js (walk env depsStudy c)), ("study_reach", js (gS.sets c)), ("lean", js ((← collectAxioms c).qsort Name.lt))]
  line "unresolved" [("d", js gD.unresolved), ("study", js gS.unresolved)]
