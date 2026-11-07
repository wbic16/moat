import Mvo.Basic

/-!
# Registry data

`currentRegistry` is the registry the instance theorem
(`Mvo.Instance`) proves accurate.

## Format contract for the data generator

This file is regenerated from the tracker's registry data. Keep this
exact shape:

```lean
import Mvo.Basic

namespace Mvo

def currentRegistry : List Entry :=
  [ ⟨1, .true, .stipulation⟩
  , ⟨2, .unknown, .open⟩
  ]

end Mvo
```

Each entry is an anonymous-constructor `Entry` literal
`⟨id, status, basis⟩` in field order (`id : Nat`, then `status`,
then `basis`), with dot-notation constructors: statuses are
`.true`, `.false`, `.unknown`, `.fiction`; bases are `.stipulation`,
`.verified`, `.refuted`, `.attributed`, `.open`, `.synthesis`,
`.estimate`, `.construction`. Every entry must be basis-conformant
(per `Mvo.allowed`) and every id distinct, or the instance theorem
will not prove — that failure is the registry's accuracy gate working.

The data below is EXAMPLE data (one or more entries per status and
every basis exactly once), standing in until the real extraction from
research.phext replaces it.
-/

namespace Mvo

/-- Example registry: ten claim-bearing units covering all four
statuses and all eight bases. -/
def currentRegistry : List Entry :=
  [ ⟨1, .true, .stipulation⟩     -- a foundation: true because we define it so
  , ⟨2, .true, .verified⟩        -- a measurement we reproduced
  , ⟨3, .false, .refuted⟩        -- a claim a counterexample killed
  , ⟨4, .unknown, .attributed⟩   -- a paper's assertion, not yet settled
  , ⟨5, .unknown, .open⟩         -- an open question in the tracker
  , ⟨6, .unknown, .synthesis⟩    -- an inference of ours, labelled as such
  , ⟨7, .unknown, .estimate⟩     -- the Research Oracle progress estimate
  , ⟨8, .fiction, .construction⟩ -- a worked example with invented entities
  , ⟨9, .true, .stipulation⟩     -- a defined word
  , ⟨10, .unknown, .attributed⟩  -- another paper's assertion
  ]

end Mvo
