# Selected verification evidence

December 14, 2026. Excerpts from actual terminal output. Personal usernames, paths and unique unit identifiers have been omitted. The functional result is reported separately.

## Pi environment

```text
Raspberry Pi Zero Rev 1.3
armv6l
Filesystem      Size  Used Avail Use% Mounted on
/dev/mmcblk0p2  3.1G  2.0G  985M  67% /
```

## Recovery signal

```text
Sending USB_KEY on GPIO23 (D+) and GPIO24 (D-).
Switch the FM-1 on now. Ctrl-C stops.
Key accepted after 17529 packets; the ROM pulled D+ up.
The ROM never let go of D+ in 8000 ms of pulses (late pulses: 175, worst 62 us).
```

Despite the reported timeout, the Fedora host enumerated the ROM:

```text
usb 1-1.3: new full-speed USB device number 63 using xhci_hcd
usb 1-1.3: New USB device found, idVendor=4c4a, idProduct=8057, bcdDevice= 3.00
usb 1-1.3: Product: WL80UBOOT1.00
usb 1-1.3: Manufacturer: WL80UBOOT1.00
usb-storage 1-1.3:1.0: USB Mass Storage device detected
scsi 4:0:0:0: Direct-Access     WL82     UBOOT1.00        1.00 PQ: 0 ANSI: 2
```

## Original flash inspection

```text
Flash chip 0x856014 (old)
Reading the flash
  100%
Read in 1.3 s (762 KB/s)
Checked: the chip's CRC32 of the flash matches the read
  model       FM-1
  bootloader  stock (M-VAVE)
  firmware    FM-1 966
  app         DAMAGED (checksum fails; it may still start)
  flash       0x856014
  loader      M-Flasher 1.3, CPU at 96 MHz
```

A separate full flash backup completed successfully and is retained privately.

## Final verification

```text
Flash chip 0x856014 (old)
Reading the flash
  100%
Read in 1.3 s (763 KB/s)
Checked: the chip's CRC32 of the flash matches the read
  model       FM-1
  bootloader  m-bootloader 2.4-395e6cc (fm1)
  firmware    FM-1 015 (stock)
  app         OK
  flash       0x856014
  loader      M-Flasher 1.3, CPU at 96 MHz
    * the installed bootloader is built for the FM-1
    - the firmware uses the FM-1 flash layout
    - flash chip 0x856014 (old)
```

## Functional validation

After disconnecting the recovery rig, the synthesizer booted normally. The keyboard produced sound and presets could be navigated easily. This is the operator's actual post-repair observation, not a claim that every feature was exhaustively tested.
