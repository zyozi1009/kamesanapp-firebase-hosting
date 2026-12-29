"""Only the validated, committed feeds are allowed on this static site."""
from pathlib import Path
import json
import re
import shutil
from freshness import deadlines

root = Path(__file__).resolve().parent
base = root.parents[1] / 'public' / 'holiday-alarm'
output = root / 'assets'
groups = {
    'v1': (244, r'(?:[a-z]{2}\.json|license\.txt)', None),
    'temperature/v1': (128, r'\d{1,3}\.tsv', 'JMA1'),
    'temperature/v2': (128, r'\d{1,3}\.tsv', 'JMA2'),
    'outlook/v1': (142, r'\d{6}\.tsv', 'HA3'),
    'hourly/v2': (142, r'\d{6}\.tsv', 'HA2'),
    'coastal/v1': (256, r'\d{1,3}\.tsv', 'HAC1'),
}

def prepare():
    if output.exists():
        shutil.rmtree(output)
    total = 0
    for group, (count, pattern, header) in groups.items():
        source = base / group
        files = sorted(source.iterdir())
        if len(files) != count or not source.resolve().is_relative_to(base.resolve()):
            raise ValueError(group)
        dest = output / 'holiday-alarm' / group
        dest.mkdir(parents=True)
        for f in files:
            if (not re.fullmatch(pattern, f.name) or f.is_symlink() or not f.is_file()
                    or not 0 < f.stat().st_size <= 1048576):
                raise ValueError(f)
            data = f.read_text()
            if header:
                first = data.split('\n', 1)[0].split('\t')
                if first[0] != header or first[2 if header in ('JMA1','JMA2') else 1] != f.stem:
                    raise ValueError(f)
            elif f.suffix == '.json':
                holiday = json.loads(data)
                if holiday['country'] != f.stem.upper() or not holiday['holidays']:
                    raise ValueError(f)
            shutil.copyfile(f, dest / f.name)
            total += f.stat().st_size
    (output / 'holiday-alarm/weather-status.json').write_text(json.dumps(deadlines(base)) + '\n')
    (output / '_headers').write_text('/holiday-alarm/*\n  Cache-Control: public, max-age=60, must-revalidate\n  X-Content-Type-Options: nosniff\n')
    print('Validated',sum(s[0] for s in groups.values()),'files,',total,'bytes')

if __name__ == '__main__':
    prepare()
