#!/usr/bin/env python3
"""Метка «создано ИИ» внутри медиафайлов приложения (kofe-app, владелец 07.12.2026; закон РК «Об ИИ», ст. 21 —
машиночитаемая пометка): XMP Iptc4xmpExt:DigitalSourceType = …/digitalsourcetype/trainedAlgorithmicMedia.
exiftool на машине нет — пишем сами, только stdlib, без перекодирования:
  JPEG — сегмент APP1 «http://ns.adobe.com/xap/1.0/» сразу после SOI (и APP0/JFIF, если есть);
  MP4  — верхний блок uuid BE7ACFCB-97A9-42E8-9C71-999491E3AFAC (место XMP в MP4 по спецификации XMP, часть 3) в конец
         файла: смещения moov/mdat не сдвигаются, +faststart (moov до mdat) остаётся.
  WebP — chunk «XMP » of the extended format (VP8X); the site menu photos from the app (menu/build_cards.py, 17.12.2026) get
         it when they are encoded (Pillow, xmp=PACKET); here — only reading it (--check, source_type), stamp() refuses WebP.
Файл под тем же именем не меняем (правило медиа приложения: новая версия — новое имя или папка): пишем копию рядом.

Запуск:  python3 -I tools/xmp_ai.py ИСХОДНЫЙ_ФАЙЛ НОВЫЙ_ФАЙЛ   — копия с меткой (новый файл не должен существовать)
         python3 -I tools/xmp_ai.py --check ФАЙЛ…              — у каждого метка есть (выход 0) или нет (выход 1)
"""
import os
import re
import struct
import sys

SOURCE_TYPE = 'http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia'
XMP_JPEG = b'http://ns.adobe.com/xap/1.0/\x00'
XMP_UUID = bytes.fromhex('BE7ACFCB97A942E89C71999491E3AFAC')
PACKET = ('<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>\n'
          '<x:xmpmeta xmlns:x="adobe:ns:meta/">\n'
          ' <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n'
          '  <rdf:Description rdf:about=""\n'
          '    xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/"\n'
          '    Iptc4xmpExt:DigitalSourceType="%s"/>\n'
          ' </rdf:RDF>\n'
          '</x:xmpmeta>\n'
          '<?xpacket end="r"?>' % SOURCE_TYPE).encode('utf-8')
_TYPE = re.compile(rb'DigitalSourceType\s*=\s*"([^"]*)"|<Iptc4xmpExt:DigitalSourceType>([^<]*)<')


def jpeg_segments(data):
    """заголовочные сегменты JPEG до SOS: [(маркер, начало, конец)]; не JPEG — ValueError"""
    if not data.startswith(b'\xff\xd8'):
        raise ValueError('не JPEG')
    out, i = [], 2
    while i + 4 <= len(data) and data[i] == 0xFF:
        marker = data[i + 1]
        if marker == 0xDA:          # SOS — дальше сжатые данные
            break
        size = struct.unpack('>H', data[i + 2:i + 4])[0]
        out.append((marker, i, i + 2 + size))
        i += 2 + size
    return out


def mp4_boxes(data):
    """верхние блоки MP4: [(тип, начало, конец)]; блоки должны покрыть файл целиком, иначе ValueError"""
    out, i = [], 0
    while i < len(data):
        if i + 8 > len(data):
            raise ValueError('MP4: хвост короче заголовка блока')
        size, kind = struct.unpack('>I4s', data[i:i + 8])
        if size == 1:
            size = struct.unpack('>Q', data[i + 8:i + 16])[0]
        elif size == 0:
            raise ValueError('MP4: блок до конца файла (size 0) — дописать в конец нельзя')
        if size < 8 or i + size > len(data):
            raise ValueError('MP4: кривой размер блока')
        out.append((kind.decode('latin-1'), i, i + size))
        i += size
    return out


def webp_chunks(data):
    """chunks of a RIFF WEBP file: [(fourcc, payload start, payload end)]; not WebP — ValueError"""
    if data[:4] != b'RIFF' or data[8:12] != b'WEBP':
        raise ValueError('не WebP')
    out, i = [], 12
    while i + 8 <= len(data):
        kind, size = data[i:i + 4], struct.unpack('<I', data[i + 4:i + 8])[0]
        if i + 8 + size > len(data):
            raise ValueError('WebP: кривой размер блока')
        out.append((kind.decode('latin-1'), i + 8, i + 8 + size))
        i += 8 + size + (size & 1)
    return out


def xmp_of(data):
    """XMP-пакет файла (bytes) или None"""
    if data[:4] == b'RIFF':
        for kind, a, b in webp_chunks(data):
            if kind == 'XMP ':
                return data[a:b]
        return None
    if data.startswith(b'\xff\xd8'):
        for marker, a, b in jpeg_segments(data):
            if marker == 0xE1 and data[a + 4:a + 4 + len(XMP_JPEG)] == XMP_JPEG:
                return data[a + 4 + len(XMP_JPEG):b]
        return None
    for kind, a, b in mp4_boxes(data):
        if kind == 'uuid' and data[a + 8:a + 24] == XMP_UUID:
            return data[a + 24:b]
    return None


def source_type(data):
    """значение DigitalSourceType из XMP файла или None"""
    xmp = xmp_of(data)
    m = _TYPE.search(xmp) if xmp else None
    return (m.group(1) or m.group(2)).decode('utf-8') if m else None


def stamp(data):
    """те же байты с XMP-меткой; метка уже есть — ValueError (второй раз не пишем)"""
    if xmp_of(data) is not None:
        raise ValueError('XMP уже есть')
    if data[:4] == b'RIFF':
        raise ValueError('WebP: метку пишем при кодировании (Pillow, xmp=PACKET), не дописываем')
    if data.startswith(b'\xff\xd8'):
        segs = jpeg_segments(data)
        at = segs[0][2] if segs and segs[0][0] == 0xE0 else 2       # после APP0/JFIF — он должен идти первым
        body = XMP_JPEG + PACKET
        return data[:at] + b'\xff\xe1' + struct.pack('>H', len(body) + 2) + body + data[at:]
    kinds = [k for k, _, _ in mp4_boxes(data)]
    if 'moov' not in kinds or 'mdat' not in kinds:
        raise ValueError('MP4: нет moov или mdat')
    return data + struct.pack('>I', 8 + 16 + len(PACKET)) + b'uuid' + XMP_UUID + PACKET


def main(argv):
    if len(argv) >= 2 and argv[0] == '--check':
        bad = [f for f in argv[1:] if source_type(open(f, 'rb').read()) != SOURCE_TYPE]
        for f in bad:
            print('нет метки ИИ:', f)
        return 1 if bad else 0
    if len(argv) != 2:
        print(__doc__)
        return 2
    src, dst = argv
    if os.path.exists(dst):
        print('уже есть, не перезаписываю:', dst)
        return 1
    with open(src, 'rb') as fh:
        out = stamp(fh.read())
    with open(dst, 'xb') as fh:
        fh.write(out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
