# Week 6: AMUX2_3V_DH sign-off

## Requirements
ngspice (tested 42), Magic >= the version the PDK tech file asks for (8.3.411 for PDK 0fe599b),
Netgen, Python 3, SKY130A PDK, OpenLane 1.x.

## Setup (inside Week-6/)
- `layout/AMUX2_3V_DH.mag`: the final Week-5 layout.
- Schematic netlist for LVS and pre-layout: `../Week-5/netlist/AMUX2_3V_DH_sch_pwr.spice`.
- `openlane/amux_top/`: `config.tcl`, `macro.cfg`, `src/` from the Week-5 OpenLane design.
- `select=1` passes I0, `select=0` passes I1.

## Run (from Week-6/)
    export PDK_ROOT=/path/containing/sky130A
    python3 signoff/signoff.py drc extract lvs     # where Magic is new enough (OpenLane container)
    python3 signoff/signoff.py pvt                 # where ngspice is installed
    python3 signoff/signoff.py openlane            # inside OpenLane container; also writes STA status
    python3 signoff/signoff.py report              # writes results/SIGNOFF.md

## Clean-clone test
After a good run:
    mkdir -p signoff/reference && cp results/pvt_results.csv signoff/reference/
Commit, push, then:
    signoff/clean_clone.sh https://github.com/<you>/<repo>.git
Evidence is written to `docs/clean_clone_evidence.txt`.

## What is measured
3 corners x 3 supplies x 3 temperatures, pre- and post-layout: DC output error over 0..VDD with the
other input at the opposite level, delay (50-50 %), rise/fall (10-90 %) for both inputs and for select.
Load 100 fF, ideal sources, 100 ps input edges. Limits (10 mV, 10 ns) are placeholders: set and justify your own.
Extraction includes parasitic capacitance, not wire resistance.

## STA
Uses the OpenLane timing results. An analog macro's Liberty file is normally a placeholder, so STA
says nothing about the MUX's own timing; that comes from the PVT table.
