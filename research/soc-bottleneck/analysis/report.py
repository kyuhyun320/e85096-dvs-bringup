"""Regenerate study tables and SVG plots using only Python's standard library."""
import csv
import re
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'data'
STAGES = 'raw bayer lut rgb fb qbuf'.split()
COLORS = ['#116195', '#009785', '#d77624', '#7445a2', '#c64561', '#546371']


def frames(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    assert [int(r['frame']) for r in rows] == list(range(600))
    rows = rows[30:]
    times = [int(r['timestamp_ns']) for r in rows]
    assert all(a < b for a, b in zip(times, times[1:]))
    fps = (len(times)-1)*1e9 / (times[-1]-times[0])
    errors = sum(bool(int(r['flags']) & 64) for r in rows)
    return rows, fps, errors


def profile(folder):
    path, = folder.glob('profile*.csv')
    rows, fps, errors = frames(path)
    stages = [[int(r[s+'_ns']) / 1e6 for s in STAGES] for r in rows]
    normal = [sum(v) for v, r in zip(stages, rows) if r['lut_updated'] == '0']
    perf = (folder / 'perf.txt').read_text()
    def count(event):
        return int(re.search(r'(?m)^ *([0-9,]+) +'+event+r'\b', perf)[1].replace(',', '')) / 1e9
    return [fps, errors,
            mean(map(sum, stages)), mean(normal), count('cycles'), count('instructions'),
            *map(mean, zip(*stages))]


def plot(name, title, labels, series, stacked=False):
    width = 960
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 430" width="{width}" height="430">',
           '<rect width="100%" height="100%" fill="#f6f9fc"/>',
           '<g font-family="Arial,sans-serif" fill="#18344b" font-size="15">']
    def label(x, y, value, anchor='start', size=15):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}">{value}</text>')
    label(32, 39, title, size=24)
    for i, key in enumerate(series):
        x = 35+i*(875//len(series))
        svg.append(f'<rect x="{x}" y="61" width="15" height="15" fill="{COLORS[i]}"/>')
        label(x+22, 74, key)
    groups = list(zip(*series.values()))
    assert len(groups) == len(labels) and all(len(v)==len(labels) for v in series.values())
    top = max(map(sum if stacked else max, groups))*1.08
    for i in range(5):
        y = 368-66*i
        label(76, y+5, f'{top*i/4:,.1f}', 'end')
        svg.append(f'<path d="M84 {y} H935" stroke="#cfdae5"/>')
    step = 850/len(labels)
    for j, (key, group) in enumerate(zip(labels, groups)):
        x = 84+(j+0.5)*step
        label(x, 398, key, 'middle', 14)
        w = step*0.71/(1 if stacked else len(group))
        base = 368
        for i, value in enumerate(group):
            left = x-step*0.355+(0 if stacked else i*w)
            h = value*264/top
            svg.append(f'<rect x="{left}" y="{base-h}" width="{w-1}" height="{h}" fill="{COLORS[i]}"/>')
            if stacked:
                base -= h
            elif len(labels)<=5:
                label(left+w/2, base-h-6, f'{value:.1f}' if w < 50 else f'{value:.3f}', 'middle', 13)
        if stacked:
            label(x, base-6, f'{sum(group):.3f}', 'middle')
    (ROOT/'figures'/f'{name}.svg').write_text('\n'.join(svg+['</g></svg>','']))


versions = ['V1','V2','V3','V4','V5']
loads = ['C0','C1','C2','C4','C0R']
memory = DATA/'memory-study'
run, = memory.glob('contention-*')
results = {v: profile(DATA/'pmu-study'/v.lower()) for v in versions}
results.update({c: profile(run/c) for c in loads})
with (ROOT/'summary.csv').open('w', newline='') as stream:
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['run','fps','errors','total_ms','normal_ms','cycles_B','instructions_B',
                     *(s+'_ms' for s in STAGES)])
    capture, capture_fps, capture_errors = frames(DATA/'src'/'capture-1920x1080.csv')
    assert all(int(r[k+'_ns']) == 0 for r in capture for k in STAGES[:-1])
    # No live pipeline or matching PMU run. Only QBUF is timed.
    writer.writerow(['Capture Only', round(capture_fps, 9), capture_errors,
                     *([''] * (4 + len(STAGES) - 1)),
                     round(mean(int(r['qbuf_ns']) for r in capture)/1e6, 9)])
    for key, row in results.items():
        writer.writerow([key, *(round(v, 9) for v in row)])


def values(index, keys=versions):
    return [results[k][index] for k in keys]


plot('fps','FHD input | processed frames per second',versions,{'FPS':values(0)})
plot('stages','Mean pipeline time | ms per frame',versions,
     {s.upper():values(i+6) for i,s in enumerate(STAGES)},True)
plot('pmu','Process counters | billions per 600-frame run',versions,
     {'Cycles':values(4),'Instructions':values(5)})
plot('contention','Contention and recovery | C0 = 100',loads,
     {key:[100*x/results['C0'][i] for x in values(i,loads)]
      for key,i in [('Non-LUT-update time',3),('Cycles',4),('Instructions',5)]})
lat, bw = (memory/'memory-baseline.txt').read_text().strip().split('BANDWIDTH')
latency = list(csv.reader(lat.strip().splitlines()[2:]))
bandwidth = list(csv.reader(bw.strip().splitlines()[1:]))
assert [r[0] for r in latency] == [r[0] for r in bandwidth]
sizes = [str(int(r[0])//1024) for r in latency]
plot('hierarchy','Dependent access latency | working set in KiB',sizes,
     {'ns / access':[float(r[1]) for r in latency]})
plot('bandwidth','Software throughput | working set in KiB',sizes,
     {key:[float(r[i]) for r in bandwidth] for i,key in [(1,'Read MB/s'),(2,'Copy MB/s')]})
freq = {}
for version in ['v4','v5']:
    lines = (DATA/'monitoring-v5'/version/'dvfs.txt').read_text().splitlines()
    for key in ['policy0','policy4','17000010.devfreq_mif']:
        samples = [int(line.split()[1]) for line in lines if line.startswith(key+' ')]
        assert len(samples) == sum(line.startswith('=====') for line in lines)
        freq.setdefault(key.split('.')[-1], []).append(mean(samples)/1000)
plot('dvfs','DVFS | mean sampled frequency (MHz)', ['V4','V5'],freq)
