load AMUX2_3V_DH
proc B {layer x1 y1 x2 y2} {
  box [format %.3f $x1]um [format %.3f $y1]um [format %.3f $x2]um [format %.3f $y2]um
  if {[catch {paint $layer} e]} {puts "PAINTERR $layer: $e"}
}
B metal4 0.24 0.00 1.84 5.44
B metal4 3.54 0.00 5.14 5.44
B via1   0.62 4.80 0.88 5.06
B metal2 0.50 4.76 0.98 5.18
B via2   0.60 4.84 0.88 5.12
B metal3 0.40 4.74 1.08 5.24
B via3   0.56 4.82 0.88 5.14
B via1   4.21 0.10 4.47 0.36
B metal2 4.06 0.00 4.62 0.42
B via2   4.20 0.07 4.48 0.35
B metal3 4.00 0.00 4.68 0.44
B via3   4.18 0.07 4.50 0.39
save AMUX2_3V_DH
drc style drc(full)
drc catchup
drc count
puts "WHY: [drc listall why]"
quit -noprompt
