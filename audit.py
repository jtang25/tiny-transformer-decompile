"""Regenerate every table from recorded arms without running model inference."""
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from claims import check
from inputs import ROOT, TEST_ROWS, WORK, locked
from sampling import verify_sample
from tables import build
from verify import verify


def audit():
    original = ROOT/'results'
    rows = locked()
    with TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        for size in TEST_ROWS:
            verify_sample(size)
            site = folder/str(size)
            site.mkdir()
            for record in (original/str(size)).glob('*.json'):
                if record.name != 'summary.json':
                    copyfile(record, site/record.name)
            verify(folder,size,rows)
        build(folder,list(TEST_ROWS))
        check(folder)
        for file in folder.rglob('*'):
            if file.is_file() and file.suffix in ('.md','.svg','.csv'):
                relative = file.relative_to(folder)
                assert file.read_text() == (original/relative).read_text(), f'Stale table or figure: {relative}'
        print('Tables, plots and numeric claims match the recorded data.')


if __name__ == '__main__':
    audit()
