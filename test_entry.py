import os
import struct
import subprocess
import sys
import tempfile
import unittest


class EntryGateTest(unittest.TestCase):
    def test_png_gate_and_stdlib_only(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'entry.png')
            env = dict(os.environ, ENTRY_OUT=out)
            r = subprocess.run([sys.executable, '-P', '-s', 'main.py'],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            data = open(out, 'rb').read()
            self.assertLessEqual(len(data), 1048576)
            self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
            w, h = struct.unpack('>II', data[16:24])
            self.assertEqual((w, h), (1024, 1024))
        src = open('main.py').read()
        for mod in ('import math', 'import os', 'import struct',
                    'import zlib'):
            self.assertIn(mod, src)
        self.assertNotIn('PIL', src)
        self.assertNotIn('numpy', src)


if __name__ == '__main__':
    unittest.main()
