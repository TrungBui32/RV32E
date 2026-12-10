# RV32E on Tiny Tapeout GF180

This project ports the multicycle RV32E ASIC to Tiny Tapeout GF180MCU-D using the 3.3 V seven-track standard-cell library. The original SKY130 repository remains separate. Experimental measurements are kept in local `runs/` artifacts and reported separately.

The target shuttle is **Tiny Tapeout GF 26g**, with a **3x4 (12-tile)** footprint. Use the repository's **`main`** branch for the Tiny Tapeout submission: it contains the complete project metadata in `info.yaml`, hardware documentation in `docs/info.md`, RTL and verification sources. Pushes run the GF GDS, precheck, gate simulation, hardware test and documentation workflows.

- RV32E with Zicsr/Zifencei, 16 integer registers, one outstanding instruction.
- Multicycle controller, one register-file read port, shared ALU, iterative shifts.
- M-mode only; direct traps, MRET, timer/external interrupts and a small CSR bank.
- No hardware multiply/divide, atomics, compressed instructions, PMP, MMU, cache or predictor.
- External 8 MiB SPI PSRAM, UART boot, one-byte UART receive mailbox.
- One-shot countdown timer and GPIO for software-driven Ethernet SPI.
- Target clock 10 MHz; the selected Tiny Tapeout footprint is configured in `info.yaml`.

The optional `EMBEDDED=0` CPU parameter exists only to validate common RV32I datapaths with upstream tests; the ASIC always instantiates the 16-register configuration.

```sh
python3 scripts/build_firmware.py
python3 scripts/test_minimal.py
python3 -m pip install -r test/requirements.txt
(cd test && make -f Makefile.spi && make)
bash scripts/test_peripherals.sh
```

Use a bare-metal GCC toolchain with RV32E/ILP32E support. The build helper handles older implicit versus newer explicit Zicsr/Zifencei ISA names.

For common-datapath upstream tests:

```sh
python3 scripts/test_minimal.py --upstream \
  --riscv-tests /path/to/riscv-tests --riscv-env /path/to/riscv-test-env/p
```

See [hardware/boot details](docs/info.md) and [verification commands](docs/validation.md). The `port/rv32e-gf180` branch preserves the GF port development history.
