from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import IniParseError, load_documents, merge_documents, render_ini


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='inimerge',
        description='Merge layered INI files with later files winning.',
    )
    parser.add_argument('inputs', nargs='+', type=Path, metavar='INI')
    parser.add_argument('--out', type=Path, help='write merged output to a file')
    parser.add_argument('--check', action='store_true', help='return exit code 1 on parse errors')
    parser.add_argument('--version', action='version', version='inimerge 0.1.0')
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        documents = load_documents(args.inputs)
    except OSError as exc:
        print(f'inimerge: cannot read {exc.filename}: {exc.strerror}', file=sys.stderr)
        return 2
    except IniParseError as exc:
        print(f'inimerge: {exc}', file=sys.stderr)
        return 1 if args.check else 2
    text = render_ini(merge_documents(documents))
    if args.out is None:
        sys.stdout.write(text)
        return 0
    try:
        args.out.write_text(text, encoding='utf-8')
    except OSError as exc:
        print(f'inimerge: cannot write {exc.filename}: {exc.strerror}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
