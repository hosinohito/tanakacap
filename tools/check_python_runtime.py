"""Validate the interpreter before changing dependencies or staging a release."""
import argparse
from pathlib import Path
import platform
import struct
import sys

RUNTIME_FILES = ('python.exe', 'pythonw.exe', 'python3.dll', 'python311.dll',
                 'vcruntime140.dll', 'vcruntime140_1.dll', 'LICENSE.txt')
RUNTIME_DIRS = ('Lib', 'DLLs', 'tcl')


def version_errors(requested=None):
    errors = []
    if sys.platform != 'win32' or struct.calcsize('P') != 8 or platform.machine().lower() not in ('amd64', 'x86_64'):
        errors.append('Windows x64 Python is required.')
    if platform.python_implementation() != 'CPython' or sys.version_info[:2] != (3, 11):
        errors.append('CPython 3.11 is required by the pinned runtime.')
    if requested:
        parts = requested.split('.')
        if len(parts) not in (2, 3) or not all(p.isdigit() for p in parts):
            errors.append('Use a Python version such as 3.11 or 3.11.16.')
        elif tuple(map(int, parts)) != sys.version_info[:len(parts)]:
            errors.append(f'Existing interpreter {platform.python_version()} does not match requested {requested}.')
    return errors


def check(release=False, requested=None):
    errors = version_errors(requested)
    try:
        import tkinter
        tkinter.Tcl().eval('info patchlevel')  # No window or camera is opened.
    except Exception as exc:
        errors.append(f'Tk/Tcl support is required for the UI: {exc}')
    if release:
        base = Path(sys.base_prefix)
        errors.extend(f'Missing portable runtime file: {base / name}' for name in RUNTIME_FILES if not (base / name).is_file())
        errors.extend(f'Missing portable runtime directory: {base / name}' for name in RUNTIME_DIRS if not (base / name).is_dir())
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--release', action='store_true')
    parser.add_argument('--requested')
    args = parser.parse_args()
    problems = check(args.release, args.requested)
    for problem in problems:
        print(problem)
    if problems:
        print('Environment was not replaced. Preserve/rename .venv and select a suitable Python installation before retrying setup.')
    else:
        print('Python runtime check: OK')
    raise SystemExit(bool(problems))
