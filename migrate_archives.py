"""一次性迁移历史归档：运行 python migrate_archives.py，可安全重复执行。"""

from datetime import date
from hashlib import sha256
from pathlib import Path


def migrate_archives(root=None):
    root = (Path(root) if root is not None else
            Path(__file__).resolve().parent / 'archives').resolve(strict=True)
    moves = []
    # 先检查全部源文件和目标，避免日期无效或目标冲突时发生部分迁移。
    for source in sorted(root.iterdir()):
        if source.is_dir():
            continue
        day = date.fromisoformat(source.stem)
        if source.is_symlink() or source.name != '{}.md'.format(day.isoformat()):
            raise ValueError('Invalid archive: {}'.format(source))
        target = root / str(day.year).zfill(4) / str(day.month).zfill(2) / source.name
        target.resolve().relative_to(root)
        for directory in (target.parent.parent, target.parent):
            if (directory.exists() or directory.is_symlink()) and not directory.is_dir():
                raise NotADirectoryError('Archive directory is blocked: {}'.format(directory))
        if target.exists() or target.is_symlink():
            raise FileExistsError('Archive already exists: {}'.format(target))
        moves.append((source, target, sha256(source.read_bytes()).digest()))

    for source, target, digest in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        source.rename(target)
        if sha256(target.read_bytes()).digest() != digest:
            raise RuntimeError('Archive content changed: {}'.format(target))
    return len(moves)


if __name__ == '__main__':
    print('Migrated {} archives.'.format(migrate_archives()))
