# AI-Assisted Prompts – Week 5 Task 4

This document contains the AI prompts used for Week 5 Task 4: Design and integrate a new double-height 2:1 analog MUX to replace the existing AMUX2_3V placeholder.

## Phase 1 – Understanding the Existing Repository

### Prompt 1
Analyze the existing project repository and identify the required files, existing AMUX2_3V views, source files, generated files, and recommended directory structure.

## Phase 2 – Transistor-Level Circuit

### Prompt 2
Analyze the AMUX2_3V circuit architecture and determine the transistor-level implementation required for a 2:1 analog MUX.

## Phase 3 – SKY130 Model Verification

### Prompt 3
Determine and verify the exact SKY130A transistor models required for the NMOS and PMOS devices used in the MUX.

## Phase 4 – Xschem Schematic

### Prompt 4
Create the complete transistor-level design plan for the AMUX2_3V MUX using Xschem and SKY130A devices.

### Prompt 5
Generate the complete Xschem schematic for the transistor-level 2:1 analog MUX.

## Phase 5 – Pre-Layout Simulation

### Prompt 6
Create an ngspice testbench to verify both select states of the MUX.

### Prompt 7
Verify the simulation waveforms for:

- I0
- I1
- select
- select_b
- out

and confirm:

select = 0 → out follows I0

select = 1 → out follows I1

## Current Status

# AI Assisted Mixed Signal RTL-to-GDSII Flow

Project:
Recreating a mixed-signal RTL-to-GDSII flow using AI assistance.
The design integrates a digital SPI controller with an analog 2:1 multiplexer hard macro using OpenLane and SKY130.


--------------------------------------------------

## Prompt 8: Analog MUX Blackbox Generation

AI Tool:
ChatGPT GPT-5.5

Prompt:

Generate an OpenLane compatible Verilog blackbox model for a SKY130 analog 2:1 multiplexer hard macro. 
The macro should have input pins I0, I1, select and output pin out. 
It should be treated as a blackbox during synthesis.

Generated File:
AMUX2_3V.v

Purpose:

The generated file provides a Verilog abstraction of the analog multiplexer.
Since analog circuits cannot be synthesized by OpenLane digital flow, the macro is represented as a blackbox during synthesis.


--------------------------------------------------

## Prompt 9: SPI Slave RTL Generation

AI Tool:
ChatGPT GPT-5.5

Prompt:

Generate a synthesizable Verilog SPI slave module compatible with OpenLane and Yosys.
The module should receive serial data using SCK, CSB, and SDI signals.
It should generate an SDO output and store received bits into an internal register.

Generated File:
spi_slave.v

Purpose:

Creates the SPI communication block that receives digital commands used for controlling the analog multiplexer.


--------------------------------------------------

## Prompt 10: SPI Controller Wrapper Generation

AI Tool:
ChatGPT GPT-5.5

Prompt:

Generate a Verilog wrapper module named raven_spi for a mixed signal OpenLane design.
The module should instantiate the SPI slave and use the received SPI data to generate a select signal for a 2:1 analog multiplexer.

Generated File:
raven_spi.v

Purpose:

Acts as the digital control block between the SPI interface and the analog multiplexer select input.


--------------------------------------------------

## Prompt 11: Mixed Signal Top Module Generation

AI Tool:
ChatGPT GPT-5.5

Prompt:

Generate a top level Verilog module for a SKY130 mixed signal OpenLane design.
The design should instantiate a raven_spi digital controller and AMUX2_3V analog hard macro.
The SPI controller output should drive the select pin of the analog multiplexer.

Generated File:
design_mux.v

Purpose:

Integrates the digital SPI control logic with the analog multiplexer macro to create the complete mixed signal design.


--------------------------------------------------

## Prompt 12: OpenLane Configuration Generation

AI Tool:
ChatGPT GPT-5.5

Prompt:

Generate an OpenLane config.tcl file for SKY130 RTL-to-GDSII implementation.
The design should include Verilog RTL files, an external analog macro LEF file, LIB timing file and GDS file.

Generated File:
config.tcl

Purpose:

Provides OpenLane environment settings required for synthesis, floorplanning, placement, routing and final GDS generation.


--------------------------------------------------

## Prompt 13: Debugging Assistance

AI Tool:
ChatGPT GPT-5.5

Prompt:

Analyze OpenLane errors during synthesis, placement, routing and signoff stages.
Suggest modifications required in RTL, LEF, LIB or configuration files.

Purpose:

AI assistance was used to debug tool errors and successfully complete the mixed signal RTL-to-GDSII flow.

- Magic DRC
- Layout extraction
- Netgen LVS
- Post-layout ngspice simulation
- Pre-layout/post-layout comparison
- Macro view generation
- OpenLane integration
- Complete PNR
- Final DRC and LVS
- Final results and comparison
