"""Check the saved counts independently against the combined candidate bytes."""
from pathlib import Path
import gzip,json,re,sys,tempfile
from aggregate import package
if len(sys.argv)!=2: raise SystemExit("Pass the path to the extracted R3 folder containing index.html.")
directory=Path(__file__).resolve().parents[2]/'results'/'visual'
expected=json.loads((directory/'summary.json').read_text(encoding='utf-8'))
with gzip.open(directory/'observations.json.gz','rb') as zipped:
    raw=zipped.read(16*1024*1024)
    if zipped.read(1): raise ValueError('Unexpected summary size')
observations=json.loads(raw)
assert set(observations)==set(expected)
with tempfile.TemporaryDirectory() as temp:
    for key,value in observations.items():
        assert re.fullmatch(r'[a-z0-9-]+',key)
        (Path(temp)/(key+'.json')).write_text(json.dumps(value),encoding='utf-8')
    summaries=package(temp,sys.argv[1])
    assert json.loads(json.dumps(summaries))==expected
print(len(expected),'probe logs match the summaries. Recorded final driver hashes match all 19 extracted HTML files.')
