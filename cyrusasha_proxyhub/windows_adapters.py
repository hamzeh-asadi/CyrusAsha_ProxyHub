"""Read-only Windows IP Helper adapter enumeration; no DNS or child process."""
from __future__ import annotations

import ctypes as c
import ipaddress

U32 = c.c_uint32
U64 = c.c_uint64
PTR = c.c_void_p
LAN_TYPES = {6: 0, 71: 1}  # IANA Ethernet and IEEE 802.11
IF_UP = 1
AF_INET = 2


class SocketAddress(c.Structure):
    _fields_ = [("pointer", PTR), ("length", c.c_int)]


class Unicast(c.Structure):
    _fields_ = [
        ("length", U32), ("flags", U32), ("next", PTR), ("address", SocketAddress),
        ("prefix_origin", U32), ("suffix_origin", U32), ("dad_state", U32),
        ("valid", U32), ("preferred", U32), ("lease", U32), ("prefix", c.c_ubyte),
    ]


class Adapter(c.Structure):
    _fields_ = [
        ("length", U32), ("index", U32), ("next", PTR), ("name", PTR),
        ("unicast", PTR), ("anycast", PTR), ("multicast", PTR), ("dns", PTR),
        ("dns_suffix", PTR), ("description", PTR), ("friendly_name", PTR),
        ("physical_address", c.c_ubyte * 8), ("physical_length", U32),
        ("flags", U32), ("mtu", U32), ("type", U32), ("status", U32),
    ]


class GUID(c.Structure):
    _fields_ = [("data1", U32), ("data2", c.c_uint16), ("data3", c.c_uint16), ("data4", c.c_ubyte * 8)]


class InterfaceRow(c.Structure):
    _fields_ = [
        ("luid", U64), ("index", U32), ("guid", GUID),
        ("alias", c.c_uint16 * 257), ("description", c.c_uint16 * 257),
        ("physical_length", U32), ("physical", c.c_ubyte * 32), ("permanent", c.c_ubyte * 32),
        ("mtu", U32), ("type", U32), ("tunnel_type", U32), ("media_type", U32),
        ("physical_medium", U32), ("access_type", U32), ("direction_type", U32),
        ("flags", c.c_ubyte), ("status", U32), ("admin_status", U32), ("connect_state", U32),
        ("network_guid", GUID), ("connection_type", U32), ("counters", U64 * 20),
    ]


def _nodes(pointer, structure, start, end, last_field):
    visited = set()
    minimum = getattr(structure, last_field).offset + 1
    while pointer and pointer not in visited and start <= pointer <= end - c.sizeof(structure):
        visited.add(pointer)
        value = structure.from_address(pointer)
        if value.length < minimum:
            break
        yield value
        pointer = value.next


def active_physical_ipv4() -> list[ipaddress.IPv4Interface]:
    api = c.WinDLL("iphlpapi.dll", winmode=0x00000800)  # LOAD_LIBRARY_SEARCH_SYSTEM32
    addresses = api.GetAdaptersAddresses
    addresses.argtypes = [U32, U32, PTR, PTR, c.POINTER(U32)]
    addresses.restype = U32
    get_if = api.GetIfEntry2
    get_if.argtypes = [c.POINTER(InterfaceRow)]
    get_if.restype = U32
    size = U32(15_000)
    for _ in range(3):
        if not 0 < size.value <= 1_048_576:
            return []
        buffer = c.create_string_buffer(size.value)
        result = addresses(AF_INET, 0xE, None, buffer, c.byref(size))  # skip anycast, multicast, DNS
        if result != 111:  # ERROR_BUFFER_OVERFLOW
            break
    else:
        return []
    if result:
        return []

    start = c.addressof(buffer)
    end = start + len(buffer)
    found = []
    for adapter in _nodes(start, Adapter, start, end, "status"):
        if adapter.type not in LAN_TYPES or adapter.status != IF_UP:
            continue
        row = InterfaceRow()
        row.index = adapter.index
        if get_if(c.byref(row)) or (row.flags & 3) != 1 or row.status != IF_UP or row.tunnel_type != 0:
            continue
        for unicast in _nodes(adapter.unicast, Unicast, start, end, "prefix"):
            address = unicast.address.pointer
            if unicast.dad_state != 4 or not 1 <= unicast.prefix <= 32 or unicast.address.length < 16:
                continue
            if not address or not start <= address <= end - 16:
                continue
            raw = c.string_at(address, 8)
            if int.from_bytes(raw[:2], "little") == AF_INET:
                found.append((LAN_TYPES[adapter.type], adapter.index, ipaddress.IPv4Interface((raw[4:8], unicast.prefix))))
    return list(dict.fromkeys(row[2] for row in sorted(found, key=lambda row: row[:2])))
