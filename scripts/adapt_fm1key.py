#!/usr/bin/env python3
"""Reproduce the source edits used in the Pi Zero / Fedora FM-1 recovery.

Input: local upstream fm1key.c. Outputs: two derived C sources beside it.
The upstream code is not bundled; keep its original license and notices.
This is a case-study reproduction, not a general-purpose port.
"""
import argparse
from pathlib import Path


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected exactly one source marker: {old!r}")
    return source.replace(old, new, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to upstream fm1key.c")
    args = parser.parse_args()
    source = args.source.read_text()
    zero = replace_once(source, "CPU_SET(3, &cs);", "CPU_SET(0, &cs);")
    marker = "    /* 3 and 4. The Pi's own USB port"
    zero = replace_once(zero, marker,
        '    release_all();\n'
        '    puts("GPIO-only wiring test completed.");\n'
        '    return fails ? 5 : 0;\n\n' + marker)
    host = replace_once(zero, "Waiting for the Pi to enumerate it...",
                        "GPIO released. Check Fedora for USB detection.")
    marker = "    for (int i = 0; i < 50 && !stop; i++) {"
    if host.count(marker) != 1:
        raise ValueError("Final enumeration loop not found uniquely")
    host = host[:host.index(marker)] + "    return 0;\n}\n"
    for name, content in (("fm1key-zero.c", zero), ("fm1key-zero-host.c", host)):
        path = args.source.with_name(name)
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite {path}")
    for name, content in (("fm1key-zero.c", zero), ("fm1key-zero-host.c", host)):
        path = args.source.with_name(name)
        path.write_text(content)
        print(path)


if __name__ == "__main__":
    main()
