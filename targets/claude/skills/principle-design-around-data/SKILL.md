---
name: principle-design-around-data
description: "Shape data structures and module ownership boundaries so special cases disappear into the normal path rather than piling on branches, flags, or caller workarounds. Use only when the user types /principle-design-around-data."
disable-model-invocation: true
---

# Design Around Data

Fix the data representation and ownership boundary before adding control-flow branches. Good **Design Taste** makes special cases vanish into the normal path so edge cases have nowhere to hide.

- **Eliminate special cases:** When a branch handles "the first element," "the empty state," or one distinguished caller, reshape the data structure or invariant until one uniform path covers every case.
- **Keep boundaries honest:** Hide internal representations behind opaque interfaces, put invariant computation inside the owning callee rather than callers, and split functions instead of adding bare boolean **Flag Arguments** (**Boolean Traps**) that bundle two different contracts under one name.
- **Respect true domain seams:** Keep an explicit branch only when it models a genuine domain distinction with irreducible different constraints (such as an explicit bootstrap phase) rather than an accidental representation flaw.
- **Red flags:** Adding another state flag to work around existing special cases, leaking private structs across module boundaries, or forcing callers to remember out-of-band setup steps.
