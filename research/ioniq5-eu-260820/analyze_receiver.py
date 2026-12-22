#!/usr/bin/env python3
"""Inspect a Hyundai/LG libreceiver-lib.so for the NDG EV-model hook sites.

This is an offline research helper for a binary the owner copied from their
own head unit. It prints addresses, relocation names and the first bytes of
the EV-shim functions. It does not modify the input.

Usage:
    python analyze_receiver.py path/to/libreceiver-lib.so

Requirements: pyelftools (`pip install pyelftools`). Capstone is optional and
only used with --disasm to inspect the instructions after an address.

The output is a candidate firmware profile. A candidate is NOT validated until
the shim's own byte guards pass on the car and an owner test confirms the AA
energy model reaches Google Maps.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

try:
    from elftools.elf.elffile import ELFFile
    from elftools.elf.relocation import RelocationSection
except ImportError:
    sys.exit("Missing dependency: python -m pip install pyelftools")


# Names used by tooling/modules/ev-model/ev_aa_model_shim.c. Keep in sync there.
SYMS = {
    "isvalid": "_Z18SensorType_IsValidi",
    "sendresp": "_ZN12SensorSource18sendSensorResponseEi",
    "hsr": "_ZN12SensorSource19handleSensorRequestERK13SensorRequest",
    "adi": "_ZN12SensorSource16addDiscoveryInfoEP24ServiceDiscoveryResponse",
    "route": "_ZN12SensorSource12routeMessageEhtRK10shared_ptrI8IoBufferE",
    "qout": "_ZN13MessageRouter13queueOutgoingEhPvm",
    "vtbl": "_ZTV12SensorSource",
}

# GOT slots reached through PLT/GOT relocations, not through dlsym's value.
RELOC_SYMS = {
    "slot_isvalid": SYMS["isvalid"],
    "slot_hsr": SYMS["hsr"],
}

# Vtable offsets in the validated 260128 layout. The first function pointer is
# at vtable+0x10 (after offset-to-top and typeinfo).
VTABLE = {
    "slot_d1": 0x10,     # ~SensorSource complete
    "slot_d0": 0x18,     # ~SensorSource deleting
    "slot_route": 0x38,  # vtable[5], identity checked by the shim
    "slot_adi": 0x48,    # vtable[7], addDiscoveryInfo
}

# First bytes checked by resolve_and_validate() in ev_aa_model_shim.c for the
# original 260128 profile. Used only to report "same bytes" or "differs here".
KNOWN_260128_PROLOGUES = {
    "hsr": "41554154554889f5534889fb4881ec58",
    "adi": "4157415641554154554889fd534889f3",
    "isvalid": (
        "4883ec1883ef0164488b042528000000488944240831c083ff15"
    ),
    "d1_d0": "534889fb4881c7880300004883ec1064",
    "sendresp": "41544189f455534889fb4883ec506448",
    "qout": "4883ec1864488b042528000000488944",
}

KNOWN_260128_RVAS = {
    "isvalid": 0x1146B0,
    "sendresp": 0x0DE910,
    "hsr": 0x0DE9F0,
    "adi": 0x0DAD10,
    "route": 0x0E00B0,
    "qout": 0x0D33D0,
    "d1": 0x0E0AD0,
    "d0": 0x0E0B60,
    "vtbl": 0x40A8D8,
    "slot_isvalid": 0x416BD0,
    "slot_hsr": 0x4181E0,
}


def u64(data: bytes, off: int) -> int:
    return struct.unpack_from("<Q", data, off)[0]


class Binary:
    def __init__(self, path: Path):
        self.path = path
        self.raw = path.read_bytes()
        self.sha256 = hashlib.sha256(self.raw).hexdigest()
        self._f = path.open("rb")
        self.elf = ELFFile(self._f)

    def close(self) -> None:
        self._f.close()

    def at_vaddr(self, addr: int, size: int) -> bytes:
        """Map a virtual address through PT_LOAD; file==vaddr on this target."""
        for seg in self.elf.iter_segments():
            if seg["p_type"] != "PT_LOAD":
                continue
            start = seg["p_vaddr"]
            if start <= addr and addr + size <= start + seg["p_filesz"]:
                off = seg["p_offset"] + addr - start
                return self.raw[off : off + size]
        raise ValueError(f"vaddr {addr:#x} not backed by a PT_LOAD file range")

    def symbol(self, name: str):
        dynsym = self.elf.get_section_by_name(".dynsym")
        if dynsym is None:
            raise ValueError(".dynsym missing")
        matches = [s for s in dynsym.iter_symbols() if s.name == name]
        if len(matches) != 1:
            raise ValueError(f"expected one dynamic symbol {name!r}, got {len(matches)}")
        s = matches[0]
        if s["st_shndx"] == "SHN_UNDEF":
            raise ValueError(f"{name} is undefined/imported, not defined here")
        return s

    def relocations_for(self, name: str) -> list[tuple[str, str, int, int]]:
        """Return (section, type, r_offset, sym-index) for a GOT-like slot.

        Only R_X86_64_GLOB_DAT (6) and R_X86_64_JUMP_SLOT (7) produce the
        relocated function-pointer slots that the shim swaps. Other references
        to the same symbol (for example a pointer in a vtable or read-only
        data) are intentionally ignored.
        """
        dynsym = self.elf.get_section_by_name(".dynsym")
        out: list[tuple[str, str, int, int]] = []
        for sec in self.elf.iter_sections():
            if not isinstance(sec, RelocationSection):
                continue
            # Normal ELF files point sh_link at .dynsym; be defensive anyway.
            if sec["sh_link"] != self.elf.get_section_index(".dynsym"):
                continue
            for rel in sec.iter_relocations():
                si = rel["r_info_sym"]
                if (
                    si
                    and rel["r_info_type"] in (6, 7)
                    and dynsym.get_symbol(si).name == name
                ):
                    out.append(
                        (
                            sec.name,
                            rel["r_info_type"],
                            rel["r_offset"],
                            si,
                        )
                    )
        return out

    def relocation_values(self) -> dict[int, tuple[int, str, int, str]]:
        """Resolve R_X86_64_RELATIVE/64 targets in a read-only file view.

        Vtable function pointers are mostly filled by .rela.dyn entries; the
        file bytes can be zero before relocation. Return
        r_offset -> (value at load, section, type, symbol name).
        """
        dynsym = self.elf.get_section_by_name(".dynsym")
        out: dict[int, tuple[int, str, int, str]] = {}
        for sec in self.elf.iter_sections():
            if not isinstance(sec, RelocationSection):
                continue
            for rel in sec.iter_relocations():
                typ = rel["r_info_type"]
                if typ not in (1, 6, 7, 8):  # R_X86_64_64, GLOB_DAT, JUMP_SLOT, RELATIVE
                    continue
                addend = rel["r_addend"]
                sym_name = ""
                sym_value = 0
                si = rel["r_info_sym"]
                if si and dynsym is not None:
                    sym = dynsym.get_symbol(si)
                    sym_name = sym.name
                    if sym["st_shndx"] != "SHN_UNDEF":
                        sym_value = sym["st_value"]
                # For local/defined symbols S+A; for RELATIVE it is B+A.
                out[rel["r_offset"]] = (sym_value + addend, sec.name, typ, sym_name)
        return out


def hexs(b: bytes) -> str:
    return b.hex()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("binary", type=Path)
    ap.add_argument(
        "--disasm",
        action="store_true",
        help="also print a short Capstone disassembly of each candidate function",
    )
    ap.add_argument("--json", action="store_true", help="emit JSON-compatible text only")
    args = ap.parse_args()
    if not args.binary.is_file():
        ap.error(f"binary not found: {args.binary}")

    b = Binary(args.binary)
    try:
        if b.elf.elfclass != 64 or b.elf.little_endian is not True:
            raise ValueError("expected little-endian ELF64")
        if b.elf["e_machine"] != "EM_X86_64":
            raise ValueError("expected x86-64")

        sym_addr = {k: b.symbol(n)["st_value"] for k, n in SYMS.items()}
        reloc_matches = {k: b.relocations_for(n) for k, n in RELOC_SYMS.items()}

        print(f"file: {args.binary.name}")
        print(f"sha256: {b.sha256}")
        print(f"size: {len(b.raw)}")
        print("resolved dynamic symbols (RVA / absolute vaddr):")
        for k, v in sym_addr.items():
            print(f"  {k:9s} {v:#x}")

        print("PLT/GOT relocations for the two hooked imports:")
        for k, rows in reloc_matches.items():
            for sec, typ, off, si in rows:
                print(f"  {k:12s} {sec} type={typ} r_offset={off:#x} sym={si}")
            if not rows:
                print(f"  {k:12s} NOT FOUND")

        vt = sym_addr["vtbl"]
        vt_values: dict[str, int] = {}
        rela = b.relocation_values()
        print("SensorSource vtable function pointers:")
        for k, off in VTABLE.items():
            addr = vt + off
            raw = u64(b.at_vaddr(addr, 8), 0)
            rel = rela.get(addr)
            if raw or rel is None:
                ptr = raw
                source = "stored in file"
            else:
                ptr = rel[0]
                source = f"from {rel[1]} type={rel[2]} sym={rel[3] or '<relative>'}"
            vt_values[k] = ptr
            note = "" if ptr else "  NULL — wrong table layout"
            print(f"  {k:10s} {ptr:#x}  (vtable+{off:#x}; {source}){note}")

        print("EV-shim byte guards (first bytes at resolved symbol):")
        checks = {
            "hsr": sym_addr["hsr"],
            "adi": sym_addr["adi"],
            "isvalid": sym_addr["isvalid"],
            "sendresp": sym_addr["sendresp"],
            "qout": sym_addr["qout"],
            "d1_d0": vt_values["slot_d1"],
            "d1_d0_from_d0": vt_values["slot_d0"],
        }
        for k, addr in checks.items():
            if not addr:
                print(f"  {k:11s} skipped (no function pointer)")
                continue
            n = len(KNOWN_260128_PROLOGUES["d1_d0" if k.endswith("from_d0") else k]) // 2
            got = b.at_vaddr(addr, n)
            known = KNOWN_260128_PROLOGUES["d1_d0" if k.endswith("from_d0") else k]
            status = "SAME as 260128 guard" if hexs(got) == known else "DIFFERS / inspect"
            print(f"  {k:11s} @{addr:#x}: {hexs(got)}  {status}")

        print("candidate RVAs relative to library load base:")
        cand = {
            "isvalid": sym_addr["isvalid"],
            "sendresp": sym_addr["sendresp"],
            "hsr": sym_addr["hsr"],
            "adi": sym_addr["adi"],
            "route": sym_addr["route"],
            "qout": sym_addr["qout"],
            "d1": vt_values["slot_d1"],
            "d0": vt_values["slot_d0"],
            "vtbl": vt,
        }
        for k, v in cand.items():
            same = "same" if KNOWN_260128_RVAS.get(k) == v else f"old {KNOWN_260128_RVAS.get(k):#x}" if k in KNOWN_260128_RVAS else ""
            print(f"  {k:9s} {v:#x}  {same}")
        for k, rows in reloc_matches.items():
            for _, _, off, _ in rows:
                same = "same" if KNOWN_260128_RVAS.get(k) == off else f"old {KNOWN_260128_RVAS.get(k):#x}"
                print(f"  {k:12s} {off:#x}  {same}")

        # Cross-check vtable route pointer: the shim requires it to equal the
        # exported routeMessage address.
        route_ok = vt_values["slot_route"] == sym_addr["route"]
        print(f"route identity: {'OK' if route_ok else 'MISMATCH'}")

        if args.disasm:
            try:
                from capstone import Cs, CS_ARCH_X86, CS_MODE_64
            except ImportError:
                print("capstone not installed: python -m pip install capstone")
                return 0
            md = Cs(CS_ARCH_X86, CS_MODE_64)
            for k in ("hsr", "adi", "isvalid", "sendresp", "qout"):
                print(f"disasm {k} @{sym_addr[k]:#x}:")
                code = b.at_vaddr(sym_addr[k], 48)
                for ins in md.disasm(code, sym_addr[k]):
                    print(f"  {ins.address:#x}: {ins.mnemonic} {ins.op_str}")
    finally:
        b.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
