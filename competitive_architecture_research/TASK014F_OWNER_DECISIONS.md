# TASK014F — Owner Authorization Record

**Branch:** `exp/task014f-production-bitlstm-screen`  
**Base Commit (`research/neif2-task012-history` after TASK014E merge):** `f9694eda01c47b21741586d0c9d54ade45a84e5a`  
**Pinned Upstream (`cmix-neif-2.0`):** `35d1957a5074db802fc134126afc77b76d931761`  
**`master` (untouched):** local `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`, origin `17a3915ea7eb84d735ca46bb0d325f67f53d46c2`

---

## Authorized Project-Owner Decisions

| Decision | Authorized Selection |
|---|---|
| Architecture | Path C + Path A |
| Primary production target | Full official NEIF `comp9` (`AUX_BUILD=0`) |
| R4 status | Preserved separately and unchanged (`neural_bitlstm_persist.patch` LF SHA-256 `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2`) |
| P0 | Legacy production control (`BITLSTM_PERIODIC_RESET=1`, `BITLSTM_RESET_ON_SLOT_SWITCH=0`) |
| P1 | Disable periodic reset; retain existing slot-transition behaviour (`BITLSTM_PERIODIC_RESET=0`, `BITLSTM_RESET_ON_SLOT_SWITCH=0`) |
| P2 | Disable periodic reset; clear recurrent state on `NextSlot()` (`BITLSTM_PERIODIC_RESET=0`, `BITLSTM_RESET_ON_SLOT_SWITCH=1`) |
| P3 | Not implemented or benchmarked initially |
| Initial qualification | Strategy 2: complete `enwik9` preprocessing plus encoder-side early-stop screen |
| Final full `enwik9` | Deferred to a separate task after screening |
