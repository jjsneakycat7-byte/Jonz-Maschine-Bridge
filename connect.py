from pathlib import Path
import sys,tomllib,shutil,datetime,json
p=Path.home()/'.codex'/'config.toml'
script=Path(__file__).resolve().with_name('bridge.py')
def install(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists=path.exists()
    original=path.read_bytes() if exists else b''
    old=tomllib.loads(original.decode('utf-8-sig'))
    servers=old.get('mcp_servers',{})
    if 'jonz_maschine' in servers:
        print('Already configured. No changes made.')
        return
    extra=f"""
[mcp_servers.jonz_maschine]
command = {json.dumps(sys.executable,ensure_ascii=False)}
args = [{json.dumps(str(script),ensure_ascii=False)}]
"""
    updated=original+extra.encode()
    new=tomllib.loads(updated.decode('utf-8-sig'))
    assert new['mcp_servers']['jonz_maschine']['args']==[str(script)]
    backup=path.with_suffix('.bak-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    if not exists:
        with path.open('xb') as out:out.write(updated)
        print('Created config. Restart Codex.')
        return
    shutil.copy2(path,backup)
    if path.read_bytes()!=original:raise RuntimeError('Config changed, try again')
    with path.open('ab') as out:out.write(extra.encode())
    print('Added jonz_maschine. Restart Codex. Backup:',backup)
if __name__=='__main__':install(p)
