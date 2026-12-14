# Implementation notes

This is a documented single-device recovery, not a universal procedure. Consult [upstream fm1-revive](https://github.com/broecker/fm1-revive) and [M-Flasher](https://github.com/jvitkauskas/m-flasher) before repeating it. The recovery cable is not a normal USB cable. Flashing is destructive and can fail.

## 1. Prepare the Pi Zero

Raspberry Pi OS Lite (32-bit Bookworm) was written to a 4 GB microSD card with SSH enabled. HDMI was used to confirm boot. The Pi has no built-in Wi-Fi, so its micro-USB data port was configured for USB Ethernet gadget mode.

Add to boot partition config.txt:

```ini
[all]
dtoverlay=dwc2,dr_mode=peripheral
```

Insert `modules-load=dwc2,g_ether` after `rootwait` in cmdline.txt, keeping it on one line.

On the Pi root filesystem, create /etc/NetworkManager/system-connections/usb0.nmconnection (root-owned, mode 600):

```ini
[connection]
id=usb0
type=ethernet
interface-name=usb0
autoconnect=true
autoconnect-priority=100

[ethernet]

[ipv4]
method=manual
address1=10.42.77.2/24,10.42.77.1
dns=10.42.77.1;

[ipv6]
method=disabled
```

The udev rule /etc/udev/rules.d/99-usb0-managed.rules contained:

```text
SUBSYSTEM=="net", KERNEL=="usb0", ENV{NM_UNMANAGED}="0"
```

Boot the Pi via its USB data port and connect to Fedora. On Fedora, find the correct USB Ethernet profile using nmcli device status, then configure it (substitute actual profile and username):

```bash
sudo nmcli connection modify "<USB profile>" ipv4.method shared ipv4.addresses 10.42.77.1/24 ipv6.method disabled
sudo nmcli connection down "<USB profile>"
sudo nmcli connection up "<USB profile>"
ping -c 3 -W 2 10.42.77.2
ssh -o ConnectTimeout=8 <pi-user>@10.42.77.2
```

A changed USB port can generate a new profile. Address enumeration errors before troubleshooting IP/SSH. In this case, cable/port troubleshooting and restoring the shared profile solved the connection issues.

## 2. Assemble the circuit

Follow the [README wiring table](../README.md#hardware) and upstream wiring diagram. With the Pi unpowered, attach GPIO branches and join USB-A and USB-C D+/D−/ground at the shared nodes after the resistors. Insulate both VBUS wires; the FM-1 runs on its own charged battery. Confirm pin assignments with a meter rather than wire colors, keep wires short, and inspect for shorts before applying power.

The separate Fedora host port remained enabled for the actual recovery. The Pi's own USB data port remained connected to Fedora for SSH and power.

## 3. Adapt and build

Clone upstream, then transfer its source and the adaptation script to the Pi. The original upstream commit hash was not recorded; the script checks expected source markers and aborts if they differ.

On the Pi (substitute actual paths):

```bash
python3 /path/to/adapt_fm1key.py /path/to/fm1-revive/src/fm1key.c
cd /path/to/fm1-revive/src
gcc -O2 -Wall -Wextra -o fm1key-zero-host fm1key-zero-host.c
```

The original Pi 3 warning remains expected. The adaptation does not establish timing compatibility with every single-core Pi. The script reproduces the edits used in the actual recovery, including removal of host-local checks that did not apply to the split-host arrangement.

## 4. Trigger ROM recovery

With the FM-1 switched OFF, attach the recovery cable's USB-C end to the FM-1 and its USB-A end to the selected Fedora host port. Keep the Pi's independent USB SSH connection active. On Fedora, monitor:

```bash
sudo dmesg -w
```

On the Pi, from the source directory:

```bash
sudo ./fm1key-zero-host -t 30
```

Switch the FM-1 ON only when the program prompts. In this run the program recognized the ROM's response, reported a trim timeout, then released the GPIO lines. Fedora nevertheless detected the ROM bootloader. Check independently on Fedora:

```bash
lsusb -d 4c4a:8057
```

If present, do not power-cycle or rerun the recovery program; proceed to read-only flash inspection.

## 5. Back up and restore on Fedora

M-Flasher 0.12.1 was installed from its Fedora x86_64 RPM. See upstream releases and instructions for installation.

```bash
m-flasher info
mkdir -p ~/FM1-backup
m-flasher backup ~/FM1-backup
```

The read CRC32 matched the chip. The old flash revision was 0x856014 and application FM-1 966 failed its checksum. Keep the full backup private and make an offline copy.

Stock V15 FM-1_015.fwsc was obtained from [the official repository at the recorded commit](https://github.com/m-vave/fm1_open/blob/b178ac43c25f010c60a878056fb5331fe693fd62/sdk/firmware/FM-1_015.fwsc). The actual package checksum command output was not retained; independently verify the package and compatibility before any write.

The following writes were performed in sequence without restarting the FM-1. Review each confirmation carefully; these are destructive operations.

```bash
m-flasher bootloader
m-flasher firmware ~/Downloads/FM-1_015.fwsc
m-flasher info
```

The replacement m-bootloader 2.4-395e6cc was installed in four sectors (0x00000–0x03FFF). The tool retained the chip key and older-version settings, not the whole original boot configuration. V15 was installed in 143 sectors (0x04000–0x92FFF), preserving the new bootloader. Final readback reported FM-1 015 (stock) and app OK.

After verification I switched off the synth, disconnected the rig and powered it on normally. The keyboard produced sound and presets were easy to navigate. The Pi was shut down over SSH with sudo poweroff before unplugging power.

See [verification excerpts](verification.md).
