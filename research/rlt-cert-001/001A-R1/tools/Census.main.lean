
/-! R01.3, R01.4, R03.1, R03.2 and the classification controls of R06.2, on the ToyVault environment. -/

open R1

/-- A dependency path under D from `x` to axiom `a`. The step from `gapAt` to `next` is where the
reported set of the first lacks `a` and that of the second has it. -/
def explain (env : Environment) (g : Graph) (rep : Name → Array Name) (x a : Name) :
    Option (List Name × Name × Name) := Id.run do
  let lacks (c : Name) := !(rep c).contains a && c != a
  let reach (c : Name) := (g.sets c).contains a
  let mut parent : NameMap Name := {}
  let mut seen : NameSet := NameSet.empty.insert x
  let mut queue := #[x]
  let mut i := 0
  let mut found : Option (Name × Name) := none
  while h : i < queue.size do
    let c := queue[i]
    i := i + 1
    let some ci := env.checked.get.find? c | continue
    for d in depsD ci do
      if reach d && !lacks d then found := some (c, d); break
    if found.isSome then break
    for d in depsD ci do
      if reach d && !seen.contains d then
        seen := seen.insert d; parent := parent.insert d c; queue := queue.push d
  let some (c, d) := found | return none
  let mut path := [c]
  let mut cur := c
  while true do
    match parent.find? cur with
    | some p => path := p :: path; cur := p
    | none => break
  return some (path, c, d)

def classify (reported d : Array Name) (study : Array Name) : String :=
  if reported.size < d.size && sub reported d then "STORED_INCOMPLETE"
  else if reported == d && study != d then "WALK_DIFFERENCE"
  else if reported == d then "AGREE" else "OTHER"

def census : MetaM Unit := do
  let env ← getEnv
  let (st, exts) := stored env
  let gD := mkGraph env depsD
  let gS := mkGraph env depsStudy
  line "graph" [("constants", toJson gD.names.size), ("edges_D", toJson gD.edges), ("edges_study", toJson gS.edges),
    ("unresolved_D", js gD.unresolved), ("unresolved_study", js gS.unresolved), ("modules", toJson env.header.moduleNames.size),
    ("modules_with_stored_data", toJson exts), ("stored_entries", toJson st.size),
    ("axioms", js (gD.axioms.map (gD.names[·]!)))]
  -- Every constant with stored data against D.
  let mut n := 0; let mut inc := 0; let mut exc := 0; let mut absent := 0
  let mut byKind : Std.HashMap String Nat := {}
  let mut byAxiom : NameMap Nat := {}
  let mut ind := 0; let mut indInc := 0; let mut relDiff := 0; let mut relUnder := 0
  let mut directMiss := #[]
  for c in gD.names do
    let some ci := env.checked.get.find? c | continue
    let d := gD.sets c
    let s := gS.sets c
    if s != d then relDiff := relDiff + 1
    unless sub d s do relUnder := relUnder + 1
    let some axs := st.find? c | absent := absent + 1; continue
    n := n + 1
    if ci matches .inductInfo _ then ind := ind + 1
    unless sub axs d do exc := exc + 1
    unless sub d axs do
      inc := inc + 1
      byKind := byKind.insert (kindOf ci) (byKind.getD (kindOf ci) 0 + 1)
      if ci matches .inductInfo _ then indInc := indInc + 1
      for a in d do
        unless axs.contains a do
          byAxiom := byAxiom.insert a ((byAxiom.find? a).getD 0 + 1)
          if (depsD ci).contains a then directMiss := directMiss.push c
  line "census" [("with_stored_data", toJson n), ("without_stored_data", toJson absent), ("incomplete", toJson inc),
    ("excess", toJson exc), ("incomplete_by_kind", Json.mkObj (byKind.toList.map fun (k, v) => (k, toJson v))),
    ("missing_axioms", Json.mkObj (byAxiom.toList.map fun (k, v) => (toString k, toJson v))),
    ("inductives", toJson ind), ("inductives_incomplete", toJson indInc),
    ("missing_although_named_directly", js directMiss),
    ("relations_differ", toJson relDiff), ("study_relation_misses_D", toJson relUnder)]
  -- The theorems of the 001A audit.
  let mut wrong := #[]; let mut over := #[]; let mut under := #[]; let mut total := 0
  for h : i in [0:env.header.moduleNames.size] do
    let m := env.header.moduleNames[i]
    unless m.getRoot == `Extraction || m.getRoot == `Spec do continue
    for c in env.header.moduleData[i]!.constNames do
      let some (.thmInfo _) := env.checked.get.find? c | continue
      total := total + 1
      let d := gD.sets c; let s := gS.sets c; let w := walk env depsStudy c
      let lean := (← collectAxioms c).qsort Name.lt
      if w != s then wrong := wrong.push c
      unless sub w d do over := over.push c
      unless sub d w do under := under.push c
      if lean == w then continue
      let mut paths := #[]
      for a in d do
        if lean.contains a then continue
        let r := explain env gD (fun y => (st.find? y).getD (if y == c then lean else gD.sets y)) c a
        let some (p, u, v) := r | paths := paths.push (Json.mkObj [("axiom", toString a), ("path", Json.null)]); continue
        let ku := (env.checked.get.find? u).map kindOf |>.getD "?"
        let kv := (env.checked.get.find? v).map kindOf |>.getD "?"
        paths := paths.push (Json.mkObj [("axiom", toString a), ("path", js p.toArray), ("gap_at", toString u),
          ("gap_kind", ku), ("gap_module", toString ((env.getModuleIdxFor? u).map (env.header.moduleNames[·.toNat]!))),
          ("next", toString v), ("next_kind", kv)])
      line "disagreement" [("name", toString c), ("module", toString m), ("lean", js lean), ("study", js w), ("d", js d),
        ("stored", match st.find? c with | some a => js a | none => Json.null), ("class", classify lean d w), ("paths", Json.arr paths)]
  line "theorems" [("total", toJson total), ("walk_differs_from_reachability", js wrong), ("overcount", js over), ("undercount", js under)]
  -- Inductive types whose reported set lacks an axiom of a constructor.
  let mut classes : Std.HashMap String Nat := {}
  let mut examples := #[]; let mut count := 0; let mut all := 0
  for (c, ci) in env.constants.map₁.toList do
    let .inductInfo v := ci | continue
    all := all + 1
    let a := (← collectAxioms c).qsort Name.lt
    let mut hit := false
    for k in v.ctors do
      if (← collectAxioms k).any (!a.contains ·) then hit := true
    if hit then
      count := count + 1
      let k := classify a (gD.sets c) (gS.sets c)
      classes := classes.insert k (classes.getD k 0 + 1)
      examples := examples.push (toString c)
  line "inductives" [("total", toJson all), ("fewer_than_a_constructor", toJson count),
    ("classes", Json.mkObj (classes.toList.map fun (k, v) => (k, toJson v))), ("names", toJson (examples.qsort (· < ·)))]
  -- Controls of R06.2: complete data gives no report, one planted gap gives exactly one.
  let probe := `Spec.VaultInvariants.Solvent
  let clean := gD.names.filter fun c => classify (gD.sets c) (gD.sets c) (gS.sets c) == "STORED_INCOMPLETE"
  let planted := gD.names.filter fun c => classify (if c == probe then #[] else gD.sets c) (gD.sets c) (gS.sets c) == "STORED_INCOMPLETE"
  line "controls" [("complete_data_reports", toJson clean.size), ("planted", js planted)]

set_option maxHeartbeats 0 in
set_option maxRecDepth 100000 in
#eval census
