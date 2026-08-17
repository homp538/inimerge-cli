from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import load_documents, merge_documents, render_ini


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='inimerge',
        description='Merge layered INI files with later files winning.',
    )
    parser.add_argument('inputs', nargs='+', type=Path, metavar='INI')
    parser.add_argument('--out', type=Path, help='write merged output to a file')
    parser.add_argument('--check', action='store_true', help='return exit code 1 on parse errors')
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    documents = load_documents(args.inputs)
    text = render_ini(merge_documents(documents))
    if args.out is None:
        sys.stdout.write(text)
    else:
        args.out.write_text(text, encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
