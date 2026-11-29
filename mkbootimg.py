#!/usr/bin/env python3
"""AOSP bootimg v0 packer (no external deps). Used by CI and locally."""
import argparse, struct, os, sys


def pad(data, pagesize):
    n = (-len(data)) % pagesize
    return data + b'\x00' * n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kernel', required=True)
    ap.add_argument('--ramdisk', required=True)
    ap.add_argument('--second', default=None)
    ap.add_argument('--base', default='0x80000000')
    ap.add_argument('--kernel_offset', default='0x00008000')
    ap.add_argument('--ramdisk_offset', default='0x01000000')
    ap.add_argument('--second_offset', default='0x00f00000')
    ap.add_argument('--tags_offset', default='0x00000100')
    ap.add_argument('--pagesize', type=int, default=2048)
    ap.add_argument('--cmdline', default='')
    ap.add_argument('--board', default='')
    ap.add_argument('--product', default='')
    ap.add_argument('--os_version', default='0x0e04090c',
                    help='bits: (a<<25)|(b<<18)|(c<<11)|y  ; default matches Z3 stock')
    ap.add_argument('--pad_to', type=int, default=0,
                    help='pad output to this many bytes with zeros (stock Z3 = 12315944)')
    ap.add_argument('--id_hex', default='',
                    help='override the 32-byte id field (hex); stock Z3 uses a non-standard value')
    ap.add_argument('--output', required=True)
    a = ap.parse_args()

    pagesize = a.pagesize
    base = int(a.base, 0)
    kernel_addr = base + int(a.kernel_offset, 0)
    ramdisk_addr = base + int(a.ramdisk_offset, 0)
    second_addr = base + int(a.second_offset, 0)
    tags_addr = base + int(a.tags_offset, 0)

    kernel = open(a.kernel, 'rb').read()
    ramdisk = open(a.ramdisk, 'rb').read()
    second = open(a.second, 'rb').read() if a.second else b''

    cmdline = a.cmdline.encode()
    assert len(cmdline) < 512, 'cmdline too long'
    board = a.board.encode()[:16]
    product = a.product.encode()[:16]

    # id: sha1 over kernel+ramdisk+second sizes, but devices rarely check it
    import hashlib
    h = hashlib.sha1()
    h.update(kernel)
    h.update(ramdisk)
    h.update(second)
    h.update(struct.pack('<I', len(second)))
    img_id = h.digest()
    if a.id_hex:
        img_id = bytes.fromhex(a.id_hex.replace(' ', ''))
        assert len(img_id) == 32, 'id must be 32 bytes'
    img_id = img_id.ljust(32, b'\x00')[:32]

    hdr = b'ANDROID!'
    hdr += struct.pack('<II', len(kernel), kernel_addr)
    hdr += struct.pack('<II', len(ramdisk), ramdisk_addr)
    hdr += struct.pack('<II', len(second), second_addr)
    hdr += struct.pack('<I', tags_addr)
    hdr += struct.pack('<I', pagesize)
    hdr += struct.pack('<I', 0)     # header_version (0 = legacy)
    hdr += struct.pack('<I', int(a.os_version, 0))  # os_version
    hdr += product.ljust(16, b'\x00')
    hdr += cmdline.ljust(512, b'\x00')
    hdr += img_id
    hdr += board.ljust(16, b'\x00')
    hdr += struct.pack('<I', 0)     # page size (legacy second field)
    hdr += struct.pack('<I', 0)     # dt_size
    hdr += struct.pack('<I', 0)     # unused
    hdr = hdr.ljust(pagesize, b'\x00')

    out = hdr + pad(kernel, pagesize) + pad(ramdisk, pagesize)
    if second:
        out += pad(second, pagesize)
    if a.pad_to and len(out) < a.pad_to:
        out += b'\x00' * (a.pad_to - len(out))

    with open(a.output, 'wb') as f:
        f.write(out)
    print('wrote %s (%d bytes)' % (a.output, len(out)))
    print('  kernel  %d @ 0x%08x' % (len(kernel), kernel_addr))
    print('  ramdisk %d @ 0x%08x' % (len(ramdisk), ramdisk_addr))
    print('  tags    0x%08x  pagesize %d' % (tags_addr, pagesize))
    print('  cmdline %r' % a.cmdline)


if __name__ == '__main__':
    main()