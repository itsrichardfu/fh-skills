"""Run with python3 tests/test_workbuddy.py. Never use the real user directory."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def contents(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob('*') if p.is_file()}


def test_install():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        repo = Path(__file__).resolve().parents[1]
        home = root / 'home'
        target = home / '.workbuddy' / 'skills'
        target.mkdir(parents=True)
        source = root / 'skills'
        shutil.copytree(repo / 'skills', source, ignore=shutil.ignore_patterns('.DS_Store', '__pycache__'))
        script = root / 'install-workbuddy.py'
        shutil.copyfile(repo / script.name, script)
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONUTF8='1')
        assert Path(subprocess.check_output([sys.executable, '-c',
            'from pathlib import Path; print(Path.home())'], env=env, text=True).strip()) == home

        def run(code=0):
            result = subprocess.run([sys.executable, str(script)], env=env, cwd=root)
            assert result.returncode == code

        run()
        assert contents(target) == contents(source)
        run()
        backups = home / '.workbuddy' / 'fh-installer'
        assert not list(backups.glob('backup-*'))
        old = contents(target / 'fh-note')
        (source / 'fh-note' / 'new.md').write_text('update')
        next((source / 'fh-note' / 'templates').glob('*.md')).unlink()
        extra = source / 'fh-test-future'
        extra.mkdir()
        (extra / 'SKILL.md').write_text('---\nname: fh-test-future\ndescription: test\n---\n')
        run()
        assert contents(target) == contents(source)
        assert contents(next(backups.glob('backup-*/fh-note'))) == old
        (target / 'fh-note' / 'custom.md').write_text('user change')
        (source / 'fh-note' / 'new.md').write_text('second update')
        original = contents(target)
        run(1)
        assert contents(target) == original


if __name__ == '__main__':
    test_install()
