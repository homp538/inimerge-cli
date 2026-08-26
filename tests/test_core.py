import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from inimerge.cli import main
from inimerge.core import IniParseError, merge_documents, parse_ini, render_ini


class ParseIniTest(unittest.TestCase):
    def test_parses_globals_and_sections(self):
        doc = parse_ini('a = 1\n[db]\nhost = localhost\n', 'base.ini')
        self.assertEqual(doc.sections[''].entries['a'].value, '1')
        self.assertEqual(doc.sections['db'].entries['host'].value, 'localhost')

    def test_ignores_comments_and_blank_lines(self):
        doc = parse_ini('# note\n\n; other\nkey=value\n', 'x.ini')
        self.assertEqual(list(doc.sections[''].entries), ['key'])

    def test_duplicate_key_uses_last_value(self):
        doc = parse_ini('key = first\nkey = second\n', 'x.ini')
        self.assertEqual(doc.sections[''].entries['key'].value, 'second')

    def test_rejects_missing_equals(self):
        with self.assertRaises(IniParseError):
            parse_ini('[db]\nhost localhost\n', 'bad.ini')


class MergeTest(unittest.TestCase):
    def test_later_document_wins(self):
        base = parse_ini('[db]\nhost = base\nport = 5432\n', 'base.ini')
        local = parse_ini('[db]\nhost = local\n', 'local.ini')
        merged = merge_documents([base, local])
        self.assertEqual(merged.sections['db'].entries['host'].value, 'local')
        self.assertEqual(merged.sections['db'].entries['port'].value, '5432')
        self.assertEqual(merged.sections['db'].entries['host'].source, 'local.ini')

    def test_section_order_follows_first_seen(self):
        first = parse_ini('[alpha]\nx=1\n', 'a.ini')
        second = parse_ini('[beta]\ny=2\n', 'b.ini')
        merged = merge_documents([first, second])
        self.assertEqual(list(merged.sections), ['', 'alpha', 'beta'])


class RenderTest(unittest.TestCase):
    def test_render_includes_globals_and_sections(self):
        doc = parse_ini('root = yes\n[db]\nhost = local\n', 'x.ini')
        self.assertEqual(render_ini(doc), 'root = yes\n\n[db]\nhost = local\n')


class CliTest(unittest.TestCase):
    def test_writes_merged_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'base.ini'
            local = Path(tmp) / 'local.ini'
            out = Path(tmp) / 'merged.ini'
            base.write_text('[db]\nhost = base\nport = 5432\n', encoding='utf-8')
            local.write_text('[db]\nhost = local\n', encoding='utf-8')
            code = main([str(base), str(local), '--out', str(out)])
            self.assertEqual(code, 0)
            self.assertEqual(out.read_text(encoding='utf-8'), '[db]\nhost = local\nport = 5432\n')

    def test_check_flag_returns_one_on_parse_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / 'bad.ini'
            bad.write_text('[db]\nbroken line\n', encoding='utf-8')
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = main([str(bad), '--check'])
            self.assertEqual(code, 1)
            self.assertIn('expected key=value', stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
