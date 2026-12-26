cd /openlane/designs/design_mux/src/AMUX2_NEW/mag
export RC=$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc
export HOME=/tmp
magic -dnull -noconsole -T sky130A -rcfile $RC < pwr4_geom.tcl > geom.log 2>&1
grep -E "PAINTERR|Total DRC|WHY|rror" geom.log
if ! grep -q "Total DRC errors found: 0" geom.log; then echo "DRC NOT CLEAN - stopping"; exit 1; fi
sed -i -E 's/^flabel metal1 (s )?[0-9]+ [0-9]+ [0-9]+ [0-9]+ (.*) VGND$/flabel metal4 s 708 0 1028 1088 \2 VGND/; s/^flabel metal1 (s )?[0-9]+ [0-9]+ [0-9]+ [0-9]+ (.*) VPWR$/flabel metal4 s 48 0 368 1088 \2 VPWR/' AMUX2_3V_DH.mag
grep -nE "^(flabel|port)" AMUX2_3V_DH.mag
magic -dnull -noconsole -T sky130A -rcfile $RC < pwr4_fin.tcl > fin.log 2>&1
grep -E "rror" fin.log
grep -n "^.subckt" AMUX2_3V_DH.spice
netgen -batch lvs "AMUX2_3V_DH.spice AMUX2_3V_DH" "../spice/AMUX2_3V_DH_sch_pwr.spice AMUX2_3V_DH" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl lvs.log > /dev/null 2>&1
grep -E "Final result|no matching" lvs.log
grep -nE "SIZE|^ *PIN |LAYER" ../lef/AMUX2_3V_DH.lef | sed -n '1,40p'
if grep -q "Circuits match uniquely" lvs.log; then
  cp ../lef/AMUX2_3V_DH.lef /openlane/designs/ai_design_mux_dh/src/lef/AMUX2_3V_DH.lef
  cp ../gds/AMUX2_3V_DH.gds /openlane/designs/ai_design_mux_dh/src/gds/AMUX2_3V_DH.gds
  echo "views copied"
fi
