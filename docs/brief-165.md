# Session 165. Installation and the first tracklist

Work locally on `s165-first-run` from `5f3a5b48`. Keep the example
and all detection, store and fallback rules intact. Compare the documented
first run with an installed CLI in disposable homes. Check paths, tools,
repeated use and independent libraries. Evaluate source, archives and
Homebrew. Prepare a manual release workflow for both architectures on
macOS and Linux, without triggering it, creating tags or publishing.
Document platform limits and decisions that need the owner.

Use generated audio only. The standard check script may use its usual
tracked test inputs. No separate evaluation data access, private stores,
site release changes or deployment. See the [checklist](session-165-checklist.md).

## Implementation

Use the existing config format for the first run. A new implicit store
under the home directory would disconnect existing working directories
from their records and risk mixing libraries. Deriving store names from
paths would also change behaviour after a move or on an offline host.
Keep selection and ownership checks unchanged. Show the effective store
and the right command to recover from a missing setting or empty index.

Prefer the locked local Cargo installation until archives are available.
See [CLI archives](cli-archives.md) for the comparison, official sources,
local checks and remaining decisions.
