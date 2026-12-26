# New double-height AMUX2_3V_DH macro, clean PnR run
set ::env(DESIGN_NAME) design_mux

set ::env(VERILOG_FILES) "\
$::env(DESIGN_DIR)/src/design_mux.v \
$::env(DESIGN_DIR)/src/raven_spi.v \
$::env(DESIGN_DIR)/src/spi_slave.v"

set ::env(VERILOG_FILES_BLACKBOX) "$::env(DESIGN_DIR)/src/AMUX2_3V_DH.v"
set ::env(EXTRA_LEFS) "$::env(DESIGN_DIR)/src/lef/AMUX2_3V_DH.lef"
set ::env(EXTRA_GDS_FILES) "$::env(DESIGN_DIR)/src/gds/AMUX2_3V_DH.gds"
set ::env(EXTRA_LIBS) "$::env(DESIGN_DIR)/src/lib/AMUX2_3V_DH.lib"
set ::env(MACRO_PLACEMENT_CFG) $::env(DESIGN_DIR)/macro.cfg

set ::env(CLOCK_PORT) "SCK"
set ::env(CLOCK_PERIOD) "10"

set ::env(FP_SIZING) "absolute"
set ::env(DIE_AREA) "0 0 200 200"
set ::env(PL_TARGET_DENSITY) 0.35
set ::env(PL_RANDOM_GLB_PLACEMENT) 0
set ::env(FP_PDN_VPITCH) 30
set ::env(FP_PDN_HPITCH) 30
set ::env(FP_PDN_MACRO_HOOKS) "analog_mux VPWR VGND VPWR VGND"
set ::env(RT_MAX_LAYER) "met5"
