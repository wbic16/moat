import Mvo.RegistryData

-- The `decide` evaluation behind the instance theorem recurses over
-- the registry (uniqueness is a bounded check over every id pair, via
-- the decidability instances), which exceeds the elaborator's default
-- recursion depth at real registry scale (192 entries). Raise it for
-- this file; the kernel re-checks the resulting proof regardless.
set_option maxRecDepth 32768

/-!
# The instance theorem

The current registry — the data in `Mvo.RegistryData` — is accurate,
proved through the decidable checker, so the Lean kernel itself
re-verifies the data. After every ingestion, transition, or
restructure, the registry data is regenerated and this theorem is
re-proved; if it does not prove, the change is not done.
-/

namespace Mvo

/-- The current registry satisfies `AccurateProp`. -/
theorem currentRegistry_accurate : AccurateProp currentRegistry :=
  accurate_sound (by decide)

end Mvo
