# Recovering a hard-bricked M-VAVE FM-1 with a Raspberry Pi Zero

**Completed:** December 14, 2026 · **Outcome:** Firmware restored and normal sound and preset navigation confirmed.

<img src="images/recovery-rig.webp" alt="Pi Zero recovery rig and FM-1" width="520">

## The story

I recently bought an M-VAVE FM-1 synthesizer at a returns auction. It was advertised as power-tested, but I did not get around to testing it until more than two weeks after the auction. The display stayed black, the charging indicator was the only visible sign of life, and my Fedora computer could not detect the device over USB.

The auctioneer eventually offered an exception to its return policy, but an in-person return would have involved a trip and the original shipping cost would not be refunded. Rather than return the synth or immediately buy a dedicated programmer, I decided to investigate whether I could recover it myself.

I had an unused Raspberry Pi Zero Rev 1.3 from 2015, a soldering iron, resistors and spare USB cables. Existing community recovery projects documented other boards, including a Raspberry Pi 3, but my Zero was a single-core ARMv6 device with only one USB data port. This became a practical embedded-systems project: adapt an existing recovery method to the hardware I already owned.

## Result

| Checkpoint | Before | After |
| --- | --- | --- |
| Normal startup | Black screen | Stock interface starts |
| USB recovery | No device detected | ROM bootloader `4c4a:8057` |
| Application | `FM-1 966`, checksum failure | `FM-1 015 (stock)`, `app OK` |
| Bootloader | Stock M-VAVE | `m-bootloader 2.4-395e6cc (fm1)` |
| Audio and controls | Unresponsive in initial tests | Keyboard produces sound; presets navigate normally |
| Enclosure | Closed | Never opened |

The complete original flash was backed up before writing. The bootloader (16 KiB) and stock application (572 KiB) were installed and verified. A separate final flash read reported a valid application checksum, and I subsequently confirmed normal standalone operation, sound and preset navigation.

**Before and after firmware verification**

<img src="images/firmware-before.png" alt="Original application checksum failure" width="48%"> <img src="images/firmware-after.png" alt="Restored firmware, application checksum OK" width="48%">

<img src="images/fm1-restored.webp" alt="Restored FM-1 in normal operation" width="520">

## Diagnosis and discovery

Several cables, USB ports, switch positions and button-based recovery attempts did not restore the device. The headphone output clicked when the switch was operated on battery power, indicating that at least some circuitry was receiving power. It was not yet proof that the main processor was functional.

After forcing the processor into its built-in ROM bootloader, M-Flasher identified the older flash chip (`0x856014`), a stock bootloader and application version `FM-1 966`. The application checksum failed. The version identifier is associated with community firmware rather than the official V15 image I restored. This suggests a previous firmware modification or failed update may have caused the brick; the exact firmware variant, prior owner's actions and original cause cannot be established from the logs alone.

## Architecture

```mermaid
flowchart LR
    F[Fedora workstation] <-->|USB Ethernet, SSH and power| P[Pi Zero Rev 1.3]
    P -->|GPIO via resistors| J[Shared USB data lines]
    F <-->|Separate USB-A host connection| J
    J <-->|D+, D-, GND; no VBUS| M[FM-1 on its battery]
```

The Pi generated the recovery signal while its only USB data port remained in gadget mode for SSH. Fedora acted as the separate USB host for the synthesizer, then handled the flash backup and installation. This avoided buying another board and circumvented the lack of native ARMv6 firmware-flasher binaries.

## Hardware

- Raspberry Pi Zero Rev 1.3 (BCM2835, single-core ARMv6), 4 GB microSD, Raspberry Pi OS Lite (32-bit Bookworm).
- Fedora Linux workstation and ordinary micro-USB data cable.
- Two 220 Ω resistors, one 2.2 kΩ resistor, salvaged USB-A and USB-C cable ends, soldering iron and multimeter.
- Four wires soldered directly to unpopulated GPIO header pads.

| Pi physical pin | BCM signal | Series resistance | Shared USB node |
| --- | --- | --- | --- |
| 14 | GND | None | GND |
| 16 | GPIO23 | 220 Ω | D+ |
| 18 | GPIO24 | 220 Ω | D− |
| 22 | GPIO25 | 2.2 kΩ | D− |

The Fedora USB-A and FM-1 USB-C ends share D+, D− and ground on the USB side of the resistors. Both VBUS leads are disconnected and individually insulated; the FM-1 operates on its charged battery. The flat cable had nonstandard wire colors, so contacts were identified by continuity rather than color. This circuit is based on the upstream [fm1-revive](https://github.com/broecker/fm1-revive) design.

![Split-host GPIO recovery circuit](docs/recovery-wiring.svg)

## What I adapted

The upstream C recovery tool targeted the Raspberry Pi 3. I reviewed its assumptions and used AI-assisted source edits to adapt it to the Zero:

- CPU affinity changed from core 3 to core 0.
- Host-specific checks were adapted for a separate Fedora USB host.
- The final local enumeration wait was removed; Fedora's kernel logs became the authoritative USB detection evidence.

The code compiled on the Pi with GCC. On the first recovery run, the ROM accepted the USB key after 17,529 packets. The program reported an oscillator-trim timeout at 8,000 ms, but Fedora successfully enumerated `4c4a:8057` / `WL80UBOOT1.00`. This was an important troubleshooting lesson: the actual host-side evidence mattered more than the program's timeout alone.

I then used M-Flasher on Fedora to inspect and back up the flash, install the recovery-friendly m-bootloader and restore official firmware V15. The stock firmware does not imply the factory bootloader was restored: the replacement bootloader was deliberately retained for easier future recovery.

[Photographs and terminal evidence](docs/photo-gallery.md)

## Reproducing the project

- [Implementation notes and commands](docs/recovery-notes.md)
- [Source adaptation script](scripts/adapt_fm1key.py)
- [Selected verification evidence](docs/verification.md)

## Challenges and lessons learned

- Headless Linux administration: USB gadget networking provided SSH and internet access to a Pi without built-in Wi-Fi.
- Layered troubleshooting: USB enumeration errors (-71 and -110), changing NetworkManager profiles and link-local IP addressing were diagnosed separately. Reusing the correct connection profile restored SSH.
- Hardware integration: directly soldered GPIO wiring, nonstandard USB cable pinouts and a separate host path.
- Resourcefulness: the existing legacy Pi, salvaged cables and available components replaced the need to purchase a dedicated recovery board.
- Data preservation and validation: full flash backup, verified readback and real-world audio/controls testing.
- AI-assisted engineering: I worked with ChatGPT to analyze the upstream source and adapt the workflow; I assembled the circuit, operated the systems and verified the results on physical hardware.

## Tools

Fedora · Raspberry Pi OS · Bash · SSH · NetworkManager · USB · GPIO · C · Python · GCC · Git · soldering · multimeter · firmware diagnostics and verification.

## Credits and limitations

- [broecker/fm1-revive](https://github.com/broecker/fm1-revive) — upstream MIT-licensed C recovery tool and circuit.
- [kurogedelic/FM-1-transporter](https://github.com/kurogedelic/FM-1-transporter) — community recovery protocol work.
- [jvitkauskas/m-flasher](https://github.com/jvitkauskas/m-flasher) — flash inspection, backup and installation.
- [m-vave/fm1_open](https://github.com/m-vave/fm1_open) — stock firmware source.

This is a new adaptation and documented recovery of one unit, not an original implementation of the USB recovery protocol or proof of universal compatibility. The trim timeout remains unresolved. Flashing can cause data loss or leave a device unbootable. Read the upstream documentation, verify hardware and firmware compatibility, and back up the original flash before writing. No proprietary firmware, unit identifiers, original flash dumps or upstream source files are redistributed. Preserve upstream MIT license notices when distributing derived source.
