
/-! R02.2, in the defining file: one shared pass in the order that the exporter uses, and three
controlled orders for a single structure. -/
open R1
#eval show MetaM Unit from do
  let env ← getEnv
  let (st, _) := stored env
  let order := env.checked.get.constants.foldStage2 (fun a n _ => a.push n) #[]
  for (c, a) in pass env st.find? order do
    line "predicted" [("name", toString c), ("axioms", js a)]
  for i in [0:64] do
    let s := Name.mkSimple s!"S{i}"; let k := s ++ `mk
    let get (o : Array Name) (c : Name) := ((pass env st.find? o).find? (·.1 == c)).map (·.2) |>.getD #[]
    line "order" [("type", toString s), ("type_first", js (get #[s, k] s)), ("constructor_first", js (get #[k, s] s)),
      ("constructor_itself", js (get #[k, s] k)), ("fresh", js (get #[s] s)), ("first_in_export",
        toString ((order.find? fun c => c == s || c == k).getD .anonymous))]
