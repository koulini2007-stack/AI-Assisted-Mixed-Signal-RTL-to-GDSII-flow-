load AMUX2_3V_DH
proc R {layer x1 y1 x2 y2} {
  box [format %.3f $x1]um [format %.3f $y1]um [format %.3f $x2]um [format %.3f $y2]um
  if {[catch {paint $layer} e]} {puts "PAINTERR $layer: $e"}
}
proc rep {tag} {
  drc catchup
  puts "DRC@$tag: [drc listall count]"
}
proc nmos {ox oy pb pt botc} {
  R mvndiff $ox [expr {$oy+0.44}] [expr {$ox+1.08}] [expr {$oy+1.44}]
  R poly [expr {$ox+0.29}] [expr {$oy+$pb}] [expr {$ox+0.79}] [expr {$oy+$pt}]
  foreach x {0.06 0.85} {
    set a [expr {$ox+$x}]; set b [expr {$ox+$x+0.17}]
    R mvndiffc $a [expr {$oy+0.50}] $b [expr {$oy+1.38}]
    R locali $a [expr {$oy+0.42}] $b [expr {$oy+1.46}]
    R viali $a [expr {$oy+0.50}] $b [expr {$oy+1.38}]
  }
  if {$botc} {
    R polycont [expr {$ox+0.37}] [expr {$oy+0.08}] [expr {$ox+0.71}] [expr {$oy+0.25}]
    R locali [expr {$ox+0.29}] [expr {$oy+0.08}] [expr {$ox+0.79}] [expr {$oy+0.25}]
    R viali [expr {$ox+0.37}] [expr {$oy+0.08}] [expr {$ox+0.71}] [expr {$oy+0.25}]
    R metal1 [expr {$ox+0.31}] [expr {$oy+0.02}] [expr {$ox+0.77}] [expr {$oy+0.28}]
  }
}
proc pmos {ox oy pb pt topc} {
  R mvpdiff [expr {$ox+0.18}] [expr {$oy+0.50}] [expr {$ox+1.26}] [expr {$oy+1.50}]
  R poly [expr {$ox+0.47}] [expr {$oy+$pb}] [expr {$ox+0.97}] [expr {$oy+$pt}]
  foreach x {0.24 1.03} {
    set a [expr {$ox+$x}]; set b [expr {$ox+$x+0.17}]
    R mvpdiffc $a [expr {$oy+0.56}] $b [expr {$oy+1.44}]
    R locali $a [expr {$oy+0.48}] $b [expr {$oy+1.52}]
    R viali $a [expr {$oy+0.56}] $b [expr {$oy+1.44}]
  }
  if {$topc} {
    R polycont [expr {$ox+0.55}] [expr {$oy+1.735}] [expr {$ox+0.89}] [expr {$oy+1.905}]
    R locali [expr {$ox+0.47}] [expr {$oy+1.735}] [expr {$ox+0.97}] [expr {$oy+1.905}]
    R viali [expr {$ox+0.55}] [expr {$oy+1.735}] [expr {$ox+0.89}] [expr {$oy+1.905}]
    R metal1 [expr {$ox+0.49}] [expr {$oy+1.705}] [expr {$ox+0.95}] [expr {$oy+1.965}]
  }
}
proc ptap {x1 x2 y1 y2} {
  R mvpsubdiff $x1 $y1 $x2 $y2
  R locali $x1 $y1 $x2 $y2
  R mvpsubdiffcont [expr {$x1+0.3}] $y1 [expr {$x2-0.3}] $y2
  R viali [expr {$x1+0.3}] $y1 [expr {$x2-0.3}] $y2
}
proc ntap {x1 x2 y1 y2} {
  R mvnsubdiff $x1 $y1 $x2 $y2
  R locali $x1 $y1 $x2 $y2
  R mvnsubdiffcont [expr {$x1+0.3}] $y1 [expr {$x2-0.3}] $y2
  R viali [expr {$x1+0.3}] $y1 [expr {$x2-0.3}] $y2
}
proc P {name layer x1 y1 x2 y2} {
  box [format %.3f $x1]um [format %.3f $y1]um [format %.3f $x2]um [format %.3f $y2]um
  if {[catch {label $name center $layer} e]} {puts "LABELERR $name: $e"}
}

# ---- stage 1: nwell + devices ----
R nwell 0.0 2.35 5.40 5.44
nmos 0.40 0.55 0.31 1.60 0
nmos 2.03 0.55 0.00 1.60 1
nmos 3.45 0.55 0.00 1.60 1
pmos 0.22 2.20 0.36 1.63 0
pmos 1.85 2.20 0.36 1.985 1
pmos 3.27 2.20 0.36 1.985 1
# inverter gate: poly join + contact + pad
R poly 0.69 2.10 1.19 2.60
R polycont 0.77 2.235 1.11 2.405
R locali 0.69 2.235 1.19 2.405
R viali 0.77 2.235 1.11 2.405
R metal1 0.71 2.18 1.17 2.44
rep devices

# ---- stage 2: taps + rails ----
ptap 0.40 5.00 0.12 0.29
ntap 0.40 5.00 4.85 5.02
R metal1 0.20 0.05 5.20 0.41
R metal1 0.20 4.76 5.20 5.11
rep taps

# ---- stage 3: met1 strips ----
R metal1 0.43 0.30 0.66 1.93
R metal1 0.43 2.70 0.66 4.90
R metal1 1.22 0.99 1.45 1.93
R metal1 1.34 1.80 1.64 2.80
R metal1 1.22 2.70 1.45 3.70
R metal1 2.06 0.99 2.29 3.70
R metal1 1.92 2.05 2.29 2.95
R metal1 2.85 0.99 3.08 3.70
R metal1 3.48 0.99 3.71 3.70
R metal1 4.27 0.99 4.50 3.70
R metal1 4.27 2.05 4.64 2.95
R metal1 2.85 1.20 3.71 1.60
R metal1 2.85 2.20 3.71 2.70
rep met1

# ---- stage 4: via1 + met2 (select, selb) ----
R via1 0.81 2.18 1.07 2.44
R via1 2.44 0.57 2.70 0.83
R via1 3.86 0.57 4.12 0.83
R via1 2.44 3.905 2.70 4.165
R via1 3.86 3.905 4.12 4.165
R via1 1.36 2.20 1.62 2.46
R metal2 0.81 0.57 1.07 2.44
R metal2 0.81 0.57 3.38 0.83
R metal2 3.18 0.57 3.38 4.165
R metal2 3.18 3.905 4.12 4.165
R metal2 1.36 2.20 1.62 4.60
R metal2 1.36 4.40 4.98 4.60
R metal2 2.44 3.905 2.70 4.60
R metal2 4.72 0.57 4.98 4.60
R metal2 3.86 0.57 4.98 0.83
rep met2

# ---- ports (pin order: select I0 out I1 VSS VDD) ----
P select metal2 1.50 0.57 2.20 0.83
P I0 metal1 1.95 2.10 2.25 2.90
P out metal1 2.90 2.25 3.65 2.65
P I1 metal1 4.30 2.10 4.60 2.90
P VSS metal1 2.00 0.10 3.00 0.36
P VDD metal1 2.00 4.80 3.00 5.07
if {[catch {port makeall} e]} {puts "PORTERR: $e"}
save AMUX2_3V_DH
drc catchup
puts "FINALDRC: [drc listall count]"
puts "WHY: [drc listall why]"
quit -noprompt
