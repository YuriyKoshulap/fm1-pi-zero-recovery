# Photo gallery

Photographs and terminal evidence from the December 2026 recovery. Some photographs were taken after the repair to document the retained hardware. Terminal photographs are from the original diagnostic output or subsequent read-only inspection. The unique unit ID is obscured in the two firmware verification photographs.

## Recovery hardware

<img src="../images/recovery-rig.webp" alt="Raspberry Pi Zero recovery rig with salvaged USB connectors and restored FM-1 in the background" width="550">

The complete recovery rig: Raspberry Pi Zero, three resistors, and the USB-A and USB-C connectors.

<img src="../images/soldering-close-up.webp" alt="Direct-soldered GPIO connections on the Pi Zero" width="550">

Direct connections to the unpopulated GPIO header, with the resistor network attached. This is a temporary prototype, not a permanent insulated assembly. Wire colors are nonstandard; identify signals by continuity rather than color.

<img src="../images/resistor-network.webp" alt="Close-up of the three-resistor network and shared USB data wiring" width="550">

Detail of the resistor network.

<img src="../images/rpi-identification.webp" alt="Raspberry Pi Zero v1.3 PCB marking" width="550">

Board identification: Raspberry Pi Zero v1.3, marked 2015.

## Software and recovery evidence

<img src="../images/pi-zero-development.webp" alt="Pi Zero beside laptop showing ARMv6 and compiled recovery files" width="550">

The ARMv6 development environment and compiled recovery program, inspected over SSH after the repair.

<img src="../images/source-adaptation.webp" alt="Terminal diff of upstream C code and the Pi Zero host adaptation" width="650">

The C source diff shows the CPU affinity change, modified self-test and removal of the final host-local enumeration loop.

<img src="../images/rom-recovery.webp" alt="Fedora kernel log showing successful USB enumeration of the ROM bootloader 4c4a:8057" width="850">

Historical kernel output showing the ROM bootloader detected by Fedora.

### Before and after

<img src="../images/firmware-before.png" alt="Original application firmware FM-1 966 with a failed checksum" width="800">

Original flash inspection: application checksum failed.

<img src="../images/firmware-after.png" alt="Stock FM-1 015 application with a valid checksum and verified write" width="800">

Final flash inspection: stock firmware 015, replacement bootloader and application checksum OK. The unique unit ID is redacted in both photographs.

## Restored instrument

<img src="../images/fm1-restored.webp" alt="Powered-on FM-1 displaying Woodwind 6 preset with a waveform" width="700">

The synthesizer running normally after recovery. Sound output and preset navigation were also confirmed by hands-on testing.
