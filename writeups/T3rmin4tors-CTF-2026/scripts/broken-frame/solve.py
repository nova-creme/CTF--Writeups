#!/usr/bin/env python3
import struct, zlib, subprocess

data = open('snapshot.dat', 'rb').read()
png = bytearray(data[:data.find(b'PK\x03\x04')])

png[0:8] = b'\x89PNG\r\n\x1a\n'          # restore PNG magic
png[12:16] = b'IHDR'                     # fix chunk type
length = struct.unpack('>I', png[8:12])[0]
crc = zlib.crc32(bytes(png[12:12 + 4 + length])) & 0xffffffff
png[12 + 4 + length:12 + 8 + length] = struct.pack('>I', crc)

open('/tmp/scan.png', 'wb').write(png)
open('/tmp/inner.zip', 'wb').write(data[data.find(b'PK\x03\x04'):])
