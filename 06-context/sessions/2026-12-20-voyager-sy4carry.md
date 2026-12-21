### 2026-12-20 — Updates keep the installed sy accepted

SessionID: 2026-12-20-voyager-sy4carry
--- SESSION BLOCK ---
Date: 2026-12-20
Machine: Personal MacBook Pro
Surface: Claude Code
Project(s): 26-synapse
Summary: Added the build step "keep the installed sy accepted in the new build" to the Synapse recipe in 02-shared-references/review-recipes.json. An update used to carry the app's approval to the new build but not the approval of the bundled sy, so linear-sy was refused (seen on the 2026-12-14 update). synapse/scripts/rebuild-mac.sh already did this (Synapse D272).
Open: The step runs only once the hook pin on each Mac includes it. No full real update has been run with it yet. A first registration of sy stays Sean's to do.
--- END BLOCK ---
