# Verification of the minimal branch

Build firmware with RV32E/ILP32E GCC . `scripts/build_firmware.py` regenerates the boot ROM and committed hexadecimal simulation fixtures.

`python3 scripts/test_minimal.py` compares actual retired RV32E instructions against an independent Python ISA/memory model, with random memory backpressure. It also tests illegal high-register encodings, absent extensions/CSRs, CSR operations, synchronous traps, precise software/timer/external interrupts and MRET. With `--upstream`, it additionally validates common RV32I datapaths using the optional 32-register simulation profile. Those upstream results must not be described as RV32E ABI tests.

Pin-level tests are `make` for UART boot and `make -f Makefile.spi` for PSRAM. `scripts/test_peripherals.sh` tests the memory map, GPIO input/output, timer, UART mailbox and peripheral side effects without an application. The smoke stimulus uploads its entire image and checks checksum/length rejection, readback, execution, warm reset and pad release. Assembly stimuli and the independent instruction oracle exercise hardware; no OS or web application is part of this branch.

Physical implementation uses GF180MCU-D, `gf180mcu_fd_sc_mcu7t5v0` at nominal 3.3 V, pinned support tools and `ghcr.io/librelane/librelane:3.0.17`. `scripts/harden.sh` runs the flow; `scripts/verify_layout.py --run runs/wokwi` runs official GF precheck and functional gate simulation after a complete layout exists. Detailed-route DRC, LVS and extracted STA determine physical validity. Global-route congestion does not waive final DRC.

Also inspect maximum transition and capacitance checks at every signoff corner. The default flow can finish with warnings for those checks; positive setup/hold slack and a successful precheck do not establish full electrical signoff. Gate simulation uses unit-delay cells rather than back-annotated SDF; extracted STA checks timing separately.

Setup, hold, maximum transition and maximum capacitance checks are fatal across all nine GF RC/PVT corners. Repair loads all nine GF corners, including slow/max-RC 3.00 V / 125 C and fast/min-RC 3.60 V / -40 C. The 10 MHz clock and external PSRAM timing budget are preserved. SKY130 cell restrictions, wire-RC overrides and corner names are not used in this port.

The local flow uses the GF PDK revision pinned by LibreLane 3.0.17 (`54435919abffb937387ec956209f9cf5fd2dfbee`). The GitHub GDS action explicitly selects that LibreLane version. Precheck may use the separate GF checking revision selected by the official action; gate simulation uses the PDK recorded in the build artifact.

Experimental measurements and logs live in ignored local `runs/` directories; they are reported separately rather than placed in the README. No remote push or tapeout submission is part of these scripts.
