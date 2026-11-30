#!/usr/bin/env python3
"""Extrai a miniatura PNG embutida em um arquivo .skp e salva como JPEG.
Uso: python3 thumb.py <arquivo.skp> <saida.jpg>
O PNG dentro do .skp costuma vir com bytes corrompidos no meio, entao os
chunks sao percorridos com resync; depois o resultado e cortado para tirar
as faixas pretas/coloridas do glitch e as margens brancas."""
import sys, zlib, struct, io
from PIL import Image

def chunks(d, off):
    """Percorre os chunks PNG a partir de off, com resync em corrupcao."""
    out, p, n = [], off + 8, len(d)
    while p + 8 <= n:
        ln = struct.unpack(">I", d[p:p+4])[0]
        typ = d[p+4:p+8]
        if not typ.isalpha() or ln > 20_000_000:
            nxt = d.find(b"IDAT", p + 1)
            if nxt < 0 or nxt - 4 <= p:
                break
            p = nxt - 4
            continue
        out.append((typ, d[p+8:p+8+ln]))
        p += 12 + ln
        if typ == b"IEND":
            break
    return out

def decode(d, off):
    cs = chunks(d, off)
    hdr = next((c for t, c in cs if t == b"IHDR"), None)
    if not hdr:
        return None
    w, h, depth, color = struct.unpack(">IIBB", hdr[:10])
    if depth != 8 or color not in (2, 6) or not (0 < w < 5000 and 0 < h < 5000):
        return None
    raw = b"".join(c for t, c in cs if t == b"IDAT")
    try:
        data = zlib.decompressobj().decompress(raw)
    except zlib.error:
        return None
    ch = 3 if color == 2 else 4
    stride = w * ch
    rows, prev, pos = [], bytearray(stride), 0
    while pos + 1 + stride <= len(data):
        f = data[pos]; line = bytearray(data[pos+1:pos+1+stride]); pos += 1 + stride
        for i in range(stride):
            a = line[i-ch] if i >= ch else 0
            b = prev[i]
            c = prev[i-ch] if i >= ch else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line)); prev = line
    if not rows:
        return None
    im = Image.frombytes("RGBA" if ch == 4 else "RGB", (w, len(rows)), b"".join(rows))
    return im.convert("RGB")

def crop(im):
    """Corta faixas pretas/glitch embaixo e margens brancas em volta."""
    w, h = im.size
    px = im.load()
    bot = h
    while bot > 8:
        row = [px[x, bot-1] for x in range(0, w, max(1, w // 40))]
        if sum(sum(p) for p in row) / len(row) > 60:
            break
        bot -= 1
    im = im.crop((0, 0, w, bot))
    bg = Image.new("RGB", im.size, (255, 255, 255))
    from PIL import ImageChops
    bbox = ImageChops.difference(im, bg).getbbox()
    if bbox and (bbox[2]-bbox[0]) > 16 and (bbox[3]-bbox[1]) > 16:
        im = im.crop(bbox)
    return im

def main(src, dst):
    d = open(src, "rb").read()
    best, off = None, 0
    while True:
        off = d.find(b"\x89PNG\r\n\x1a\n", off)
        if off < 0:
            break
        im = decode(d, off)
        if im and (best is None or im.size[0] * im.size[1] > best.size[0] * best.size[1]):
            best = im
        off += 8
    if best is None:
        print("nopng", src); return 1
    im = crop(best)
    im.thumbnail((360, 360))
    im.save(dst, "JPEG", quality=82)
    print("ok", dst, im.size)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
