# inimerge-cli

Layered INI merger for configuration trees where a base file is
overridden by environment or machine-local files.

## Context

Local config often arrives in layers: defaults from the package,
then a shared file, then a developer override. This utility keeps
that workflow explicit by merging plain INI files left to right.

## Behaviour

- Later input files override earlier values with the same section and key.
- Keys and sections keep the order in which they first appear.
- Blank lines and full-line comments starting with `#` or `;` are ignored.
- Duplicate keys inside one file use the last value in that file.
- Values are stored as raw strings; no interpolation or env expansion runs.

## Usage

```sh
python -m inimerge base.ini local.ini --out merged.ini
```

Given `base.ini`:

```ini
[db]
host = base
port = 5432
```

and `local.ini`:

```ini
[db]
host = local
```

`merged.ini` contains `host = local` and keeps `port = 5432`.

## Caveats

- Inline comments after values are treated as part of the value.
- Section names are case-sensitive.
- Comments are not preserved in the merged output.
- Empty files are allowed and leave earlier values untouched.

## Tests

```sh
python -m unittest discover -s tests
```
