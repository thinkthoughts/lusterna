# Minimal reproduction

Needs Lean v4.36.0 through elan. No Mathlib and no model.

```bash
lean +leanprover/lean4:v4.36.0 -o Def.olean Def.lean
LEAN_PATH=. lean +leanprover/lean4:v4.36.0 Use.lean
lean +leanprover/lean4:v4.36.0 Local.lean
```

`Use.lean` imports `Def.lean` and prints:

```
'S15' does not depend on any axioms
'S15.mk' depends on axioms: [Classical.choice]
't15' does not depend on any axioms
```

`Local.lean` holds the same declarations and the same commands in one file. It prints `[Classical.choice]` for all three.

The name `S15` matters: the order in which Lean visits the constants of a file depends on their names. The construction follows Lean issue [#15226](https://github.com/leanprover/lean4/issues/15226).
