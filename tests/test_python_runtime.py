import unittest
from unittest.mock import patch
from tools import check_python_runtime as runtime


class PythonRuntimeTests(unittest.TestCase):
    def test_requested_patch_is_not_silently_ignored(self):
        with patch.object(runtime.sys, 'version_info', (3, 11, 16)), patch.object(runtime.sys, 'platform', 'win32'), patch.object(runtime.struct, 'calcsize', return_value=8), patch.object(runtime.platform, 'machine', return_value='AMD64'), patch.object(runtime.platform, 'python_implementation', return_value='CPython'):
            self.assertEqual(runtime.version_errors('3.11'), [])
            self.assertEqual(runtime.version_errors('3.11.16'), [])
            self.assertTrue(runtime.version_errors('3.11.9'))
            self.assertTrue(runtime.version_errors('3.12'))
            self.assertTrue(runtime.version_errors('python.exe'))

    def test_unsupported_architecture_and_python(self):
        with patch.object(runtime.sys, 'version_info', (3, 12, 0)), patch.object(runtime.struct, 'calcsize', return_value=4):
            self.assertGreaterEqual(len(runtime.version_errors()), 2)

    def test_portable_files_required_only_for_release(self):
        with patch.object(runtime, 'version_errors', return_value=[]), patch('pathlib.Path.is_file', return_value=False), patch('pathlib.Path.is_dir', return_value=False):
            self.assertEqual(runtime.check(), [])
            errors = runtime.check(release=True)
            self.assertEqual(len(errors), len(runtime.RUNTIME_FILES) + len(runtime.RUNTIME_DIRS))
            self.assertTrue(any('python311.dll' in error for error in errors))

    def test_missing_tk_explained(self):
        with patch.object(runtime, 'version_errors', return_value=[]), patch.dict('sys.modules', {'tkinter': None}):
            self.assertIn('Tk/Tcl', runtime.check()[0])
