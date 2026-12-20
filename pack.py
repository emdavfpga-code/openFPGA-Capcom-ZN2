"""Build EmDav Capcom ZN-2 (.rom) images from user-supplied MAME ZIPs and loose files.

Usage examples:
  python pack.py sfex2 "sfex2.zip" "coh3002c.zip" "dl-1425.bin" --root D:/
  python pack.py all /path/to/mame/roms --root ./dist
"""
import argparse
import hashlib
import pathlib
import zipfile
import zlib

P = pathlib.Path

PACKED_SIZE = 55844880  # 0x3542010 bytes

# Shared Capcom ZN-2 BIOS & QSound DSP16A firmware
COMMON_ROMS = {
    'e860ea8b': (524288, 'm534002c-59.ic353 / coh-3002c.353 (ZN-2 BIOS)'),
    '7808fcef': (8,      'cp10.ic652 (coh3002c BIOS CAT702 key)'),
    'd6cf5ef5': (24576,  'dl-1425.bin (QSound DSP16A firmware)'),
}

# All 7 Capcom ZN-2 titles (MAME 0.289 ground truth).
# country_options is ordered: USA -> World/Europe -> Japan -> Asia -> Hispanic,
# so passing any regional ZIP packs automatically, or pass a specific clone alias (e.g. sfex2j).
GAMES = {
    'sfex2': {
        'title': 'Street Fighter EX2',
        'country': [
            ('sfex2u',  '8dc5317f', 'ex2u_04a.2h (USA 980526)'),
            ('sfex2',   '77e1622b', 'ex2e_04.2h (Europe 980312)'),
            ('sfex2u1', 'eb417c2c', 'ex2u_04.2h (USA 980312)'),
            ('sfex2j',  '5d603586', 'ex2j_04.2h (Japan 980312)'),
            ('sfex2a',  'ac9a872d', 'ex2a_04.2h (Asia 980312)'),
            ('sfex2h',  '68f2ef80', 'ex2h_04.2h (Hispanic 980312)'),
        ],
        'banks': [
            ('78726b17', 8388608, 'ex2-05m.3h'),
            ('be1075ed', 8388608, 'ex2-06m.4h'),
            ('6496c6ed', 8388608, 'ex2-07m.5h'),
            ('3194132e', 8388608, 'ex2-08m.2k'),
            ('075ae585', 4194304, 'ex2-09m.3k'),
        ],
        'audiocpu': [('9489875e', 131072, 'ex2_02.2e')],
        'qsound': ('14a5bb0e', 4194304, 'ex2-01m.3a', False),
        'key': ('a63d6fa6', 8, 'cp08 (sfex2 CAT702 key)'),
    },
    'sfex2p': {
        'title': 'Street Fighter EX2 Plus',
        'country': [
            ('sfex2pu', '2938118c', 'x2pu_04.2h (USA 990611)'),
            ('sfex2p',  '2cbd44ff', 'x2pe_04.2h (Europe 990611)'),
            ('sfex2pj', 'c6d0aea3', 'x2pj_04.2h (Japan 990611)'),
            ('sfex2pa', 'c437d602', 'x2pa_04.2h (Asia 990611)'),
            ('sfex2ph', 'a4f07439', 'x2ph_04.2h (Hispanic 990611)'),
        ],
        'banks': [
            ('4ee3110f', 8388608, 'x2p-05m.3h'),
            ('4cd53a45', 8388608, 'x2p-06m.4h'),
            ('11207c2a', 8388608, 'x2p-07m.5h'),
            ('3560c2cc', 8388608, 'x2p-08m.2k'),
            ('344aa227', 8388608, 'x2p-09m.3k'),
            ('2eef5931', 8388608, 'x2p-10m.4k'),
        ],
        'audiocpu': [
            ('3705de5e', 131072, 'x2p_02.2e'),
            ('6ae828f6', 131072, 'x2p_03.3e'),
        ],
        'qsound': ('14a5bb0e', 4194304, 'x2p-01m.3a', False),
        'key': ('7cc2ed68', 8, 'cp12 (sfex2p CAT702 key)'),
    },
    'rvschool': {
        'title': 'Rival Schools: United By Fate',
        'country': [
            ('rvschoolu', 'd83724ae', 'jstu_04.2h (USA 971117)'),
            ('rvschool',  '1567555a', 'jste_04.2h (Europe 971117)'),
            ('jgakuen',   '91b36f38', 'jstj_04a.2h (Japan 971216)'),
            ('jgakuen1',  '28b8000a', 'jstj_04.2h (Japan 971117)'),
            ('rvschoola', '034b1011', 'jsta_04.2h (Asia 971117)'),
        ],
        'banks': [
            ('723372b8', 4194304, 'jst-05m.3h'),
            ('4248988e', 4194304, 'jst-06m.4h'),
            ('c84c5a16', 4194304, 'jst-07m.5h'),
            ('791b57f3', 4194304, 'jst-08m.2k'),
            ('6df42048', 4194304, 'jst-09m.3k'),
            ('d7e22769', 4194304, 'jst-10m.4k'),
            ('0a033ac5', 4194304, 'jst-11m.5k'),
            ('43bd2ddd', 4194304, 'jst-12m.6k'),
            ('6b443235', 4194304, 'jst-13m.7k'),
        ],
        'audiocpu': [
            ('7809e2c3', 131072, 'jst_02.2e'),
            ('860ff24d', 131072, 'jst_03.3e'),
        ],
        'qsound': ('9a7c98f9', 4194304, 'jst-01m.3b', False),
        'key': ('99b22128', 8, 'cp06 (rvschool CAT702 key)'),
    },
    'plsmaswd': {
        'title': 'Plasma Sword: Nightmare of Bilstein',
        'country': [
            ('plsmaswd',  '154187c0', 'sg2u_04.2h (USA 980316)'),
            ('stargld2',  'cf4ce6ac', 'sg2j_04.2h (Japan 980316)'),
            ('plsmaswda', '66e5dada', 'sg2a_04.2h (Asia 980316)'),
        ],
        'banks': [
            ('f1759236', 8388608, 'sg2-05m.3h'),
            ('33de4f72', 8388608, 'sg2-06m.4h'),
            ('72f724ba', 8388608, 'sg2-07m.5h'),
            ('9e169eee', 8388608, 'sg2-08m.2k'),
            ('33f73d4c', 4194304, 'sg2-09m.3k'),
        ],
        'audiocpu': [
            ('415ee138', 131072, 'sg2_02.2e'),
            ('43806735', 131072, 'sg2_03.3e'),
        ],
        'qsound': ('643ea27b', 4194304, 'sg2-01m.3a', False),
        'key': ('4c1acdc2', 8, 'cp07 (plsmaswd CAT702 key)'),
    },
    'techromn': {
        'title': 'Tech Romancer',
        'country': [
            ('techromnu', '08aca34a', 'kiou_04.2h (USA 980914)'),
            ('techromn',  'ebd33b09', 'kioe_04.2h (Europe 980914)'),
            ('kikaioh',   '3a2a3bc8', 'kioj_04.2h (Japan 980914)'),
            ('techromna', '8ff43381', 'kioa_04.2h (Asia 980914)'),
        ],
        'banks': [
            ('98e9eb24', 8388608, 'kio-05m.3h'),
            ('be8d7d73', 8388608, 'kio-06m.4h'),
            ('ffd81f18', 8388608, 'kio-07m.5h'),
            ('17302226', 8388608, 'kio-08m.2k'),
            ('a34f2119', 8388608, 'kio-09m.3k'),
            ('7400037a', 8388608, 'kio-10m.4k'),
        ],
        'audiocpu': [
            ('174309b3', 131072, 'kio_02.2e'),
            ('0b313ae5', 131072, 'kio_03.3e'),
        ],
        'qsound': ('6dc5bd07', 4194304, 'kio-01m.3a', False),
        'key': ('02939f83', 8, 'cp09 (techromn CAT702 key)'),
    },
    'strider2': {
        'title': 'Strider 2',
        'country': [
            ('strider2u', 'b28b01c6', 'hr2u_04.2h (USA 991213)'),
            ('strider2',  '32d89b1c', 'hr2e_04.2h (Europe 991213)'),
            ('shiryu2',   '0824ee5f', 'hr2j_04.2h (Japan 991213)'),
            ('strider2a', '56ff9394', 'hr2a_04.2h (Asia 991213)'),
        ],
        'banks': [
            ('18716fe8', 8388608, 'hr2-05m.3h'),
            ('6f13b69c', 8388608, 'hr2-06m.4h'),
            ('3925701b', 8388608, 'hr2-07m.5h'),
            ('d844c0dc', 8388608, 'hr2-08m.2k'),
            ('cdd43e6b', 8388608, 'hr2-09m.3k'),
            ('d95b3f37', 4194304, 'hr2-10m.4k'),
        ],
        'audiocpu': [('acd8d385', 131072, 'hr2_02.2e')],
        # MAME strider2 uses ROM_RELOAD(0x200000, 0x200000) to mirror 2 MiB QSound ROM to 4 MiB
        'qsound': ('510a16d1', 2097152, 'hr2-01m.3a', True),
        'key': ('606edf50', 8, 'cp13 (strider2 CAT702 key)'),
    },
    'tgmj': {
        'title': 'Tetris: The Grand Master',
        'country': [
            ('tgmj', 'bb4bbb96', 'atej_04.2h (Japan 980710)'),
        ],
        'banks': [
            ('50977f5a', 4194304, 'ate-05m.3h'),
            ('05973f16', 4194304, 'ate-06m.4h'),
        ],
        'audiocpu': [('f4f6e82f', 131072, 'ate_02.2e')],
        'qsound': ('a21c6521', 4194304, 'ate-01m.3a', False),
        'key': ('22d77c59', 8, 'cp11 (tgmj CAT702 key)'),
    },
}

ALIAS_TO_GAME = {}
for gkey, spec in GAMES.items():
    ALIAS_TO_GAME[gkey] = (gkey, None)
    for clone_name, crc, _ in spec['country']:
        if clone_name != gkey:
            ALIAS_TO_GAME[clone_name] = (gkey, crc)


def scan_inputs(paths):
    """Index all files (inside ZIPs, folders, or loose files) by (crc32_hex, size)."""
    want_sizes = {sz for sz, _ in COMMON_ROMS.values()}
    for spec in GAMES.values():
        want_sizes.add(524288)
        for _, sz, _ in spec['banks']:
            want_sizes.add(sz)
        for _, sz, _ in spec['audiocpu']:
            want_sizes.add(sz)
        want_sizes.add(spec['qsound'][1])
        want_sizes.add(spec['key'][1])

    found = {}

    def ingest_file(p: P):
        if zipfile.is_zipfile(p):
            with zipfile.ZipFile(p) as zf:
                for info in zf.infolist():
                    if not info.is_dir() and info.file_size in want_sizes:
                        crc = f'{info.CRC & 0xffffffff:08x}'
                        if (crc, info.file_size) not in found:
                            data = zf.read(info)
                            if f'{zlib.crc32(data) & 0xffffffff:08x}' == crc:
                                found[(crc, info.file_size)] = data
        elif p.is_file() and p.stat().st_size in want_sizes:
            data = p.read_bytes()
            crc = f'{zlib.crc32(data) & 0xffffffff:08x}'
            found[(crc, len(data))] = data

    for raw in paths:
        p = P(raw)
        if p.is_dir():
            for child in sorted(p.rglob('*')):
                if child.is_file():
                    ingest_file(child)
        elif p.exists():
            ingest_file(p)
        else:
            raise FileNotFoundError(f'Path does not exist: {p}')
    return found


def build_game(target_name: str, found: dict):
    gkey, forced_country_crc = ALIAS_TO_GAME[target_name]
    spec = GAMES[gkey]
    missing = []

    for crc, (sz, label) in COMMON_ROMS.items():
        if (crc, sz) not in found:
            missing.append(f'{label} [{sz} B, CRC {crc}]')

    chosen_country = None
    if forced_country_crc:
        for cname, crc, label in spec['country']:
            if crc == forced_country_crc:
                if (crc, 524288) in found:
                    chosen_country = (cname, found[(crc, 524288)], label)
                else:
                    missing.append(f'{label} [524288 B, CRC {crc}]')
                break
    else:
        for cname, crc, label in spec['country']:
            if (crc, 524288) in found:
                chosen_country = (cname, found[(crc, 524288)], label)
                break
        if chosen_country is None:
            opts = ' OR '.join(f'{lbl} (CRC {crc})' for _, crc, lbl in spec['country'])
            missing.append(f'countryrom [524288 B]: {opts}')

    for crc, sz, label in spec['banks']:
        if (crc, sz) not in found:
            missing.append(f'{label} [{sz} B, CRC {crc}]')
    for crc, sz, label in spec['audiocpu']:
        if (crc, sz) not in found:
            missing.append(f'{label} [{sz} B, CRC {crc}]')

    qcrc, qsz, qlabel, qreload = spec['qsound']
    if (qcrc, qsz) not in found:
        missing.append(f'{qlabel} [{qsz} B, CRC {qcrc}]')

    kcrc, ksz, klabel = spec['key']
    if (kcrc, ksz) not in found:
        missing.append(f'{klabel} [{ksz} B, CRC {kcrc}]')

    if missing:
        raise ValueError(f'Missing ROM parts for {gkey} ({spec["title"]}):\n  - ' + '\n  - '.join(missing))

    bios = found[('e860ea8b', 524288)]
    country = chosen_country[1]
    banks = b''.join(found[(crc, sz)] for crc, sz, _ in spec['banks']).ljust(0x3000000, b'\x00')
    audiocpu = b''.join(found[(crc, sz)] for crc, sz, _ in spec['audiocpu']).ljust(0x0040000, b'\xff')
    qraw = found[(qcrc, qsz)]
    qsound = (qraw * 2) if qreload else qraw.ljust(0x0400000, b'\x00')
    dsp = found[('d6cf5ef5', 24576)][:8192]
    key_a = found[('7808fcef', 8)]
    key_b = found[(kcrc, ksz)]

    image = b''.join([bios, country, banks, audiocpu, qsound, dsp, key_a, key_b])
    if len(image) != PACKED_SIZE:
        raise RuntimeError(f'Internal size mismatch: {len(image)} != {PACKED_SIZE}')
    return gkey, chosen_country[2], image


def write_verified(out_path: P, image: bytes) -> None:
    if out_path.exists() and out_path.read_bytes()!=image:
        raise FileExistsError(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(image)
    if out_path.read_bytes() != image:
        raise IOError(f'Read-back verification failed for {out_path}')


def main() -> None:
    choices = sorted(list(ALIAS_TO_GAME.keys()) + ['all'])
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('game', choices=choices, help='ZN-2 game or regional set name (or "all")')
    parser.add_argument('files', nargs='+', help='ZIP archives, loose ROM/key files, or ROM directories')
    parser.add_argument('--root', type=P, help='SD card or extracted package root (writes Assets/capzn2/common/<game>.rom)')
    parser.add_argument('--out', type=P, help='Explicit output .rom file path')
    args = parser.parse_args()

    if args.out and (args.game=='all' or args.root): parser.error('Use --out for one game without --root')
    found = scan_inputs(args.files)
    targets = list(GAMES.keys()) if args.game == 'all' else [args.game]

    built_any = False
    for tgt in targets:
        try:
            gkey, region_label, image = build_game(tgt, found)
        except ValueError as exc:
            if args.game == 'all':
                print(f'Skipping {tgt}: {str(exc).splitlines()[0]}')
                continue
            parser.error(str(exc))

        out_file = args.out if args.out else (
            args.root / 'Assets' / 'capzn2' / 'common' / f'{gkey}.rom' if args.root else P(f'{gkey}.rom')
        )
        write_verified(out_file, image)
        if args.root and not args.out:
            write_verified(args.root / 'Assets' / {'sfex2': 'zn2sfex', 'sfex2p': 'zn2ex2p', 'rvschool': 'zn2rs', 'techromn': 'zn2tech', 'strider2': 'zn2str', 'tgmj': 'zn2tgm', 'plsmaswd': 'zn2ps'}[gkey] / 'common' / out_file.name, image)
        digest = hashlib.sha256(image).hexdigest()[:16]
        print(f'Verified {out_file} ({len(image):,} bytes, {region_label}, sha256={digest}...)')
        built_any = True

    if not built_any:
        parser.error('No complete ZN-2 sets could be packed from the supplied paths.')


if __name__ == '__main__':
    main()
