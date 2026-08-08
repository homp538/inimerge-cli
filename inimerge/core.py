from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


class IniParseError(ValueError):
    '''Raised when an INI line cannot be parsed.'''

    def __init__(self, source: str, line_no: int, message: str) -> None:
        super().__init__(f'{source}:{line_no}: {message}')
        self.source = source
        self.line_no = line_no
        self.message = message


@dataclass(frozen=True)
class ConfigEntry:
    key: str
    value: str
    source: str
    line_no: int


@dataclass
class ConfigSection:
    name: str
    entries: dict[str, ConfigEntry] = field(default_factory=dict)


@dataclass
class IniDocument:
    source: str
    sections: dict[str, ConfigSection] = field(default_factory=dict)

    def section(self, name: str) -> ConfigSection:
        return self.sections.setdefault(name, ConfigSection(name))


def parse_ini(text: str, source: str = '<memory>') -> IniDocument:
    document = IniDocument(source=source)
    current = document.section('')
    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith(('#', ';')):
            continue
        if line.startswith('['):
            if not line.endswith(']'):
                raise IniParseError(source, line_no, 'unterminated section header')
            name = line[1:-1].strip()
            if not name:
                raise IniParseError(source, line_no, 'empty section name')
            current = document.section(name)
            continue
        if '=' not in line:
            raise IniParseError(source, line_no, 'expected key=value')
        key, value = line.split('=', 1)
        key = key.strip()
        if not key:
            raise IniParseError(source, line_no, 'empty key')
        current.entries[key] = ConfigEntry(
            key=key,
            value=value.strip(),
            source=source,
            line_no=line_no,
        )
    return document


def merge_documents(documents: list[IniDocument]) -> IniDocument:
    if not documents:
        return IniDocument(source='<empty>')
    merged = IniDocument(source=', '.join(doc.source for doc in documents))
    for document in documents:
        for name, section in document.sections.items():
            target = merged.section(name)
            for key, entry in section.entries.items():
                target.entries[key] = entry
    return merged


def render_ini(document: IniDocument) -> str:
    blocks: list[str] = []
    globals_section = document.sections.get('')
    if globals_section and globals_section.entries:
        blocks.append(_render_entries(globals_section.entries))
    for name, section in document.sections.items():
        if name == '':
            continue
        lines = [f'[{name}]', _render_entries(section.entries)]
        blocks.append('\n'.join(line for line in lines if line))
    return '\n\n'.join(blocks) + ('\n' if blocks else '')


def _render_entries(entries: dict[str, ConfigEntry]) -> str:
    return '\n'.join(f'{entry.key} = {entry.value}' for entry in entries.values())


def load_documents(paths: list[Path]) -> list[IniDocument]:
    documents: list[IniDocument] = []
    for path in paths:
        documents.append(parse_ini(path.read_text(encoding='utf-8'), str(path)))
    return documents
