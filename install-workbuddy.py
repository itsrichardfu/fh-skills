"""Install an extracted FH Skills snapshot into WorkBuddy using Python 3.8+."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile


def linked(path):
    # Also avoid following Windows junctions and other reparse points.
    return path.is_symlink() or (path.exists() and
        bool(getattr(path.lstat(), 'st_file_attributes', 0) & 0x400))


def fingerprint(folder):
    digest = hashlib.sha256()
    for entry in sorted(folder.rglob('*')):
        if linked(entry):
            raise ValueError('含有链接，跳过 ' + str(entry))
        if entry.is_file():
            digest.update(entry.relative_to(folder).as_posix().encode() + b'\0')
            digest.update(hashlib.sha256(entry.read_bytes()).digest())
    return digest.hexdigest()


def install(source, home):
    root = home / '.workbuddy'
    target = root / 'skills'
    state = root / 'fh-installer'
    if not root.is_dir():
        raise ValueError('找不到 WorkBuddy 用户目录，请先核实全局技能路径')
    for folder in (root, target, state):
        if linked(folder):
            raise ValueError('请先核实重定向目录 ' + str(folder))
    packages = []
    for folder in sorted(source.iterdir()):
        name = folder.name
        if name.startswith('.') or not folder.is_dir():
            continue
        if linked(folder) or not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', name):
            raise ValueError('请核实技能目录 ' + name)
        file = folder / 'SKILL.md'
        if not file.is_file():
            raise ValueError(name + ' 缺少 SKILL.md，请检查下载是否完整')
        new = fingerprint(folder)
        header = file.read_text(encoding='utf-8-sig').split('---', 2)
        if len(header) < 3 or not re.search(r'^name:\s*' + re.escape(name) + r'\s*$', header[1], re.M):
            raise ValueError(name + ' 的技能名称与目录不一致')
        packages.append((folder, new))
    if not packages:
        raise ValueError('未找到技能')
    target.mkdir(exist_ok=True)
    state.mkdir(exist_ok=True)
    skipped = []
    for folder, new in packages:
        name = folder.name
        dest = target / name
        record = state / (name + '.json')
        try:
            if linked(dest) or linked(record) or (dest.exists() and not dest.is_dir()):
                raise ValueError('同名链接或非目录')
            current = fingerprint(dest) if dest.exists() else None
            if current and current != new:
                if not record.is_file() or json.loads(record.read_text())['sha256'] != current:
                    raise ValueError('本地改动或来源未知，保留原版')
            if current != new:
                with tempfile.TemporaryDirectory(dir=state) as temp:
                    staged = Path(temp) / name
                    shutil.copytree(folder, staged)
                    if fingerprint(staged) != new:
                        raise ValueError('复制检查未通过')
                    backup = None
                    if current:
                        if fingerprint(dest) != current:
                            raise ValueError('安装时文件已改变')
                        backup = Path(tempfile.mkdtemp(prefix='backup-', dir=state)) / name
                        dest.rename(backup)
                        print('备份', backup)
                    try:
                        staged.rename(dest)
                    except OSError:
                        if backup and not dest.exists():
                            backup.rename(dest)
                        raise
            if fingerprint(dest) != new:
                raise ValueError('回读检查未通过')
            with tempfile.TemporaryDirectory(dir=state) as temp:
                receipt = Path(temp) / 'receipt'
                receipt.write_text(json.dumps({'sha256': new}))
                receipt.replace(record)
            print('已是最新版' if current == new else ('已更新' if current else '已安装'), name)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print('需检查', name, error)
            skipped.append(name)
    print('文件核对通过', len(packages) - len(skipped), '/', len(packages), target)
    return 1 if skipped else 0


if __name__ == '__main__':
    sys.exit(install(Path(__file__).resolve().parent / 'skills', Path.home()))
