"""Verify printed reference coverage and decode the assembled film."""
import sys
import csv
import json
import subprocess as sp
from voice import V, script

out = V / 'deliverables/assembly'
pdf = out / 'Wiring-Assembly.pdf'
movie = out / 'Wiring-Assembly.mp4'
assert (out / 'Wiring-map.png').read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'
assert (out / 'Trace-a-wire.html').stat().st_size > 1_000_000
text = sp.check_output(['pdftotext', '-layout', pdf, '-']).decode().split('\f')
pages = [p for p in text if p.strip()]
assert len(pages) == 24
with (V / 'hardware/M2-wiring.csv').open() as f:
    rows = list(csv.DictReader(f))
    assert len(rows) == 44
    for i, row in enumerate(rows):
        assert row['signal'] in pages[16+i//8], row['signal']
with (V / 'hardware/M2-neck.csv').open() as f:
    leads = list(csv.DictReader(f))
    assert len(leads) == 13
    for row in leads:
        assert row['termination'] in pages[3] and row['signal'] in pages[3]
actual = sp.check_output([sys.executable, V / 'hardware/check_m2.py'])
assert actual == (V / 'reports/M2/wiring.json').read_bytes()
info = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',movie]))
streams = {s['codec_type']:s for s in info['streams']}
video = streams['video']
assert (video['width'],video['height']) == (1920,1080)
assert abs(float(video['duration'])-float(streams['audio']['duration'])) < .15
assert streams['subtitle']['codec_name'] == 'mov_text'
assert len(info['chapters']) == len(script) == 16
for chapter, (name, _) in zip(info['chapters'], script):
    assert chapter['tags']['title'].endswith(name)
assert abs(float(info['chapters'][-1]['end_time'])-float(video['duration'])) < .05
sp.run(['ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-'],check=True)
print('24 pages, 44 route labels, 13 neck leads, matching wiring audit and 16 chapters.')
print(video['nb_frames'],'frames,',video['duration'],'seconds. Audio and video decoded.')
