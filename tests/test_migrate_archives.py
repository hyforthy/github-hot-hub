import tempfile
import unittest
from pathlib import Path

from migrate_archives import migrate_archives


class ArchiveMigrationTests(unittest.TestCase):
    def test_migration_preserves_bytes_and_can_resume(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            content = '历史归档\r\n'.encode('utf-8')
            (root / '2026-11-30.md').write_bytes(content)
            self.assertEqual(migrate_archives(root), 1)
            self.assertEqual((root / '2026/11/2026-11-30.md').read_bytes(), content)
            self.assertEqual(migrate_archives(root), 0)
            (root / '2027-01-01.md').write_bytes(content)
            self.assertEqual(migrate_archives(root), 1)
            self.assertEqual((root / '2027/01/2027-01-01.md').read_bytes(), content)

    def test_conflict_is_rejected_before_any_move(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ('2026-11-30.md', '2026-12-01.md'):
                (root / name).write_bytes(b'source')
            target = root / '2026/12/2026-12-01.md'
            target.parent.mkdir(parents=True)
            target.write_bytes(b'existing')
            with self.assertRaises(FileExistsError):
                migrate_archives(root)
            self.assertEqual(len(list(root.glob('*.md'))), 2)
            self.assertEqual(target.read_bytes(), b'existing')

    def test_blocked_directory_is_rejected_before_any_move(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ('2026-11-30.md', '2026-12-01.md'):
                (root / name).write_bytes(b'source')
            blocker = root / '2026/12'
            blocker.parent.mkdir()
            blocker.write_bytes(b'blocked')
            with self.assertRaises(NotADirectoryError):
                migrate_archives(root)
            self.assertEqual(len(list(root.glob('*.md'))), 2)
            self.assertEqual(blocker.read_bytes(), b'blocked')

    def test_invalid_date_is_rejected_before_any_move(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ('2026-11-30.md', '2026-12-32.md'):
                (root / name).write_bytes(b'source')
            with self.assertRaises(ValueError):
                migrate_archives(root)
            self.assertEqual(len(list(root.glob('*.md'))), 2)


if __name__ == '__main__':
    unittest.main()
