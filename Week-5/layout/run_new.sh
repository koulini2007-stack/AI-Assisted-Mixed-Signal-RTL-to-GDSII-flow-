cd /openlane/designs/design_mux/src/AMUX2_NEW/mag
export RC=$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc
export HOME=/tmp
rm -f AMUX2_3V_DH.mag AMUX2_3V_DH.ext AMUX2_3V_DH.spice
magic -dnull -noconsole -T sky130A -rcfile $RC < build_amux.tcl > build.log 2>&1
grep -E "DRC@|FINALDRC|PAINTERR|LABELERR|PORTERR" build.log
grep "WHY" build.log | head -c 3000; echo
magic -dnull -noconsole -T sky130A -rcfile $RC < ext_new.tcl > ext.log 2>&1
echo "--- devices (bulk gate source drain) ---"
awk '/^device/{print $3,"B="$10,"G="$11,"S="$14,"D="$17}' AMUX2_3V_DH.ext
echo "--- ports in .mag ---"
grep -nE "^(flabel|port)" AMUX2_3V_DH.mag
netgen -batch lvs "AMUX2_3V_DH.spice AMUX2_3V_DH" "../spice/AMUX2_3V_DH_sch_pw1.spice AMUX2_3V_DH" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl lvs.log > /dev/null 2>&1
grep -E "Circuits match|do not match|mismatch|Final result" lvs.log | tail -5
