# AI prompts, failures and fixes

Tool: Claude. Date: 2026-12-28 to 2026-12-29.

## Prompt 1
The full Week 6 task statement (paste it here verbatim).

## Generated
signoff/signoff.py, signoff/clean_clone.sh, signoff/config.json, README.md

## Failures seen while the AI tested the scripts (stand-in circuits, NOT the Week 5 layout)
| Failure | Cause | Fix |
|---|---|---|
| Magic exited -11 | Magic 8.3.105 older than PDK requirement 8.3.411 | Built newer Magic; script now checks the version |
| PVT run exceeded the time limit | Serial simulation on one core | Parallel runs across available cores |
| DC error up to 179 mV (ff, 125 C) on a stand-in transmission-gate mux | Stand-in used native NFETs, which leak when off | Not applicable: the real design uses g5v0d10v5 devices |
| 3 DRC violations on inv_1 test cell | Tapless standard cell (nwell.4, LU.2, LU.3) | Expected; confirms DRC reports errors |

LVS negative test: a wrong device type in the schematic was reported as FAIL.
OpenLane stage: not tested by the AI.

## Prompts 2-4
Step-by-step commands; then the GitHub repository link. The AI read the repository, set sel0_input to in1
(select=0 passes I1) and pointed LVS at the Week-5 power-pin netlist.
AI preview at tt/3.3 V/27 C on the committed Week-5 netlists: pre- and post-layout PASS.

## My runs (add your failures, debugging steps and corrected results)

- Clean clone of commit bce72b4: DRC, extraction, LVS, PVT (54 points), OpenLane and STA all PASS.
- signoff/reference/pvt_results.csv was missing from that commit, so the clean-clone PVT CSV was compared with the first run's CSV directly. The reference file was added afterwards.
