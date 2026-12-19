import json,subprocess,sys,tempfile,struct
from pathlib import Path
import connect,bridge
with tempfile.TemporaryDirectory() as folder:
    fresh=Path(folder)/'new'/'config.toml'
    connect.install(fresh)
    assert connect.tomllib.loads(fresh.read_text('utf8'))['mcp_servers']['jonz_maschine']['args']==[str(connect.script)]
    config=Path(folder)/'config.toml'
    config.write_text('[mcp_servers.example]\ncommand="test"\n')
    connect.install(config)
    assert next(Path(folder).glob('config.bak-*')).read_text()=='[mcp_servers.example]\ncommand="test"\n'
    prev=config.read_bytes()
    connect.install(config)
    assert config.read_bytes()==prev
notes=[]
for bar in range(2):
    for i in range(8):notes.append([bar*1920+i*240+(i%2)*18,38,89 if i%2==0 else 60,75])
    for t in [0,350,960,1320 if not bar else 1560]:notes.append([bar*1920+t,36,110,110])
    for t in [490,1450]:notes.append([bar*1920+t,37,114,95])
req=[('initialize',dict(protocolVersion='2025-06-18')),('tools/list',{}),('tools/call',dict(name='status')),('tools/call',dict(name='export_midi',arguments=dict(notes=notes,bpm=98,channel=1))),('tools/call',dict(name='scene',arguments=dict(slot=129,channel=1)))]
lines=[json.dumps(dict(jsonrpc='2.0',method=m,params=p,id=i)) for i,(m,p) in enumerate(req)]
out=subprocess.check_output([sys.executable,'bridge.py'],input='\n'.join(lines)+'\n',text=True)
r=[json.loads(x)['result'] for x in out.splitlines()]
assert r[0]['protocolVersion']=='2025-06-18' and len(r[1]['tools'])==7 and r[4]['isError']
print(r[2])
f=Path(r[3]['content'][0]['text'])
b=f.read_bytes()
assert b[:4]==b'MThd' and struct.unpack('>I',b[18:22])[0]==len(b)-22 and b.endswith(b'\xff\x2f\x00')
print(f)
msgs=[]
bridge.send=lambda seq,bpm=120:msgs.extend(seq)
bridge.scene(2,16)
bridge.cc(74,85,1)
bridge.play([[0,36,98,240]],100,1)
assert msgs==[(0,207,1,0),(0,176,74,85),(0,144,36,98),(240,128,36,0)]
print('Passed')
