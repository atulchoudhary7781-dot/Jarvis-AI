"""Regression checks for the explicit Vercel container context allowlist."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class DockerContextTests(unittest.TestCase):
    def test_source_stage_copy_files_have_explicit_allowlist(self):
        lines = (ROOT / 'Dockerfile.vercel.dockerignore').read_text().splitlines()
        dockerfile = (ROOT / 'Dockerfile.vercel').read_text().splitlines()
        for line in dockerfile:
            if line.startswith('FROM ') and ' AS native' in line:
                break
            if not line.startswith('COPY '):
                continue
            tokens = line.split()[1:-1]
            for path in tokens:
                if path.endswith('/'):
                    self.assertTrue((ROOT / path).is_dir(), path)
                    continue
                self.assertTrue((ROOT / path).is_file(), path)
                self.assertIn('!' + path, lines, path + ' missing from allowlist')
                # The source-stage file must be re-included after the parent glob.
                parent_glob = path.rsplit('/', 1)[0] + '/*' if '/' in path else '**'
                if parent_glob in lines:
                    self.assertGreater(lines.index('!' + path), lines.index(parent_glob), path)

    def test_expensive_stages_do_not_depend_on_all_application_code(self):
        dockerfile = (ROOT / 'Dockerfile.vercel').read_text()
        assets = dockerfile.split(' AS assets', 1)[1].split('FROM python:', 1)[0]
        self.assertNotIn('COPY --from=source /app/ ./', assets)
        self.assertIn('/app/deploy/prepare_chat.py', assets)
        self.assertIn('/app/hologram/voice.py', assets)
        final = dockerfile.split('FROM python:3.13-slim-bookworm\n', 1)[1]
        self.assertLess(final.index('pip install'), final.index('COPY --from=source /app/ ./'))
        self.assertLess(final.index('COPY --from=assets /opt/amber-chat'), final.index('COPY --from=source /app/ ./'))

if __name__ == '__main__':
    unittest.main()
