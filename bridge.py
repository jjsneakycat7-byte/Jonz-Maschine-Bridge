import json,sys,time,os,struct,uuid,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
def check(v,l,h):
    if type(v)!=int or not l<=v<=h: raise ValueError(f"Expected integer {l} to {h}")
    return v
def events(notes,channel):
    ch=check(channel,1,16)-1
    if not isinstance(notes,list) or not 1<=len(notes)<=2048: raise ValueError("1 to 2048 notes required")
    ev=[]
    for tick,pitch,velocity,length in notes:
        t=check(tick,0,122879)
        p=check(pitch,0,127)
        ev.extend([(t,144+ch,p,check(velocity,1,127)),(t+check(length,1,15360),128+ch,p,0)])
    return sorted(ev)
def vlq(n):
    data=[n&127]
    while n>127:
        n>>=7
        data.insert(0,128|(n&127))
    return bytes(data)
def export(notes,bpm,channel):
    data=b'\x00\xff\x51\x03'+round(60000000/check(bpm,30,300)).to_bytes(3,'big')
    prev=0
    for t,*msg in events(notes,channel):
        data+=vlq(t-prev)+bytes(msg)
        prev=t
    data+=vlq((-prev)%1920)+b'\xff\x2f\x00'
    d=root/'Patterns'
    d.mkdir(exist_ok=True)
    f=d/('Jonz-'+uuid.uuid4().hex[:10]+'.mid')
    f.write_bytes(struct.pack('>4sIHHH4sI',b'MThd',6,0,1,480,b'MTrk',len(data))+data)
    return str(f)
def integer(lo,hi):return dict(type='integer',minimum=lo,maximum=hi)
pattern=dict(notes=dict(type='array',minItems=1,maxItems=2048,items=dict(type='array',items=integer(0,122879),minItems=4,maxItems=4)),bpm=integer(30,300),channel=integer(1,16))
fmt=' Each note is [start tick, MIDI pitch, velocity 1-127, duration ticks]. 480 ticks per beat, 1920 per bar.'
spec={}
def tool(name,description,fields,fn):
    spec[name]=(dict(name=name,description=description,inputSchema=dict(type='object',properties=fields,required=list(fields),additionalProperties=False)),fn)
tool('export_midi','Write a new MIDI file in Patterns for manual import.'+fmt,pattern,export)
def request(r):
    method=r.get('method')
    if 'id' not in r:return
    res=dict(jsonrpc='2.0',id=r['id'])
    p=r.get('params') or {}
    if method=='initialize':
        v=p.get('protocolVersion')
        result=dict(protocolVersion=v if v in ['2024-11-05','2025-03-26','2025-06-18','2025-11-25'] else '2025-06-18',capabilities={'tools':{}},serverInfo=dict(name='jonz-maschine',version='0.1.0'))
    elif method=='ping':result={}
    elif method=='tools/list':result=dict(tools=[t for t,f in spec.values()])
    elif method=='tools/call':
        try:
            t,fn=spec[p['name']]
            a=p.get('arguments',{})
            if set(a)!=set(t['inputSchema']['properties']):raise ValueError('Incorrect arguments')
            msg=fn(**a)
            failed=False
        except Exception as e:msg=str(e);failed=True
        result=dict(content=[dict(type='text',text=str(msg))],isError=failed)
    else:return dict(res,error=dict(code=-32601,message='Unknown method'))
    return dict(res,result=result)
def main():
    if len(sys.argv)>1:
        print(spec[sys.argv[1]][1](**(json.loads(sys.argv[2]) if len(sys.argv)>2 else {})))
        return
    for line in sys.stdin:
        try:reply=request(json.loads(line))
        except Exception:reply=dict(jsonrpc='2.0',id=None,error=dict(code=-32700,message='Invalid request'))
        if reply:print(json.dumps(reply),flush=True)
import ctypes as c
from ctypes import wintypes as wt
w=c.WinDLL('winmm')
u=c.WinDLL('user32')
k=c.WinDLL('kernel32')
exe=Path(os.environ['ProgramFiles'])/'Native Instruments'/'Maschine 3'/'Maschine 3.exe'
port='Jonz Maschine'
def ports():
    for i in range(w.midiOutGetNumDevs()):
        b=c.create_string_buffer(128)
        if not w.midiOutGetDevCapsW(i,b,128):yield i,c.wstring_at(c.addressof(b)+8)
k.OpenProcess.restype=wt.HANDLE
u.GetForegroundWindow.restype=wt.HWND
u.GetWindow.restype=wt.HWND
u.GetAsyncKeyState.restype=c.c_short
def windows(unverified=None):
    found=[]
    @c.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    def visit(h,_):
        h=wt.HWND(h)
        if not u.IsWindowVisible(h) or u.GetWindow(h,4):return True
        pid=wt.DWORD()
        u.GetWindowThreadProcessId(h,c.byref(pid))
        proc=wt.HANDLE(k.OpenProcess(4096,False,pid))
        if not proc and unverified is not None:
            cls=c.create_unicode_buffer(256)
            u.GetClassNameW(h,cls,256)
            if cls.value.startswith("NINormalWindow"):
                title=c.create_unicode_buffer(512)
                u.GetWindowTextW(h,title,512)
                unverified.append(title.value)
        if proc:
            path=c.create_unicode_buffer(2048)
            size=wt.DWORD(2048)
            if k.QueryFullProcessImageNameW(proc,0,path,c.byref(size)) and Path(path.value)==exe:
                title=c.create_unicode_buffer(512)
                u.GetWindowTextW(h,title,512)
                if title.value:found.append((h.value,title.value))
            k.CloseHandle(proc)
        return True
    u.EnumWindows(visit,0)
    return found
def status():
    candidates=[]
    verified=windows(candidates)
    return json.dumps(dict(installed=exe.is_file(),windows=[s for h,s in verified],unverified_NI_windows=candidates,midi_ready=port in dict(ports()).values(),outputs=list(dict(ports()).values())))
def launch():
    if windows():return 'Maschine window already open'
    os.startfile(str(exe))
    return 'Launch requested'
def toggle_play():
    wins=windows()
    if len(wins)!=1 or wins[0][0]!=u.GetForegroundWindow():raise RuntimeError('Bring the main Maschine 3 window to front and close dialogs first.')
    if any(u.GetAsyncKeyState(i)&32768 for i in [16,17,18,32,91,92]):raise RuntimeError('Release modifiers and space')
    h=wt.HWND(wins[0][0])
    if not u.IsWindowEnabled(h) or not u.PostMessageW(h,256,32,0x390001):raise RuntimeError('Key blocked')
    u.PostMessageW(h,257,32,0xc0390001)
    return 'Space posted. Playback state unknown.'
def send(seq,bpm=120):
    ids=[i for i,n in ports() if n==port]
    if len(ids)!=1:raise RuntimeError('Create one virtual MIDI port named Jonz Maschine and enable it in Maschine MIDI inputs.')
    if not windows():raise RuntimeError('Open standalone Maschine 3 first')
    h=wt.HANDLE()
    if w.midiOutOpen(c.byref(h),ids[0],0,0,0):raise RuntimeError('Port busy')
    active=set()
    try:
        start=time.perf_counter()
        for tick,s,p,v in seq:
            time.sleep(max(0,start+tick*60/bpm/480-time.perf_counter()))
            if w.midiOutShortMsg(h,s|(p<<8)|(v<<16)):raise RuntimeError('MIDI send failed')
            if s>>4==9:active.add((s-16,p))
            elif s>>4==8:active.discard((s,p))
    finally:
        for s,p in active:w.midiOutShortMsg(h,s|(p<<8))
        w.midiOutClose(h)
    return 'Sent to virtual port. Maschine routing unconfirmed.'
def play(notes,bpm,channel):
    seq=events(notes,channel)
    if seq[-1][0]*60/480/check(bpm,30,300)>20:raise ValueError('For more than 20 seconds use export_midi')
    return send(seq,bpm)
def scene(slot,channel):return send([(0,191+check(channel,1,16),check(slot,1,128)-1,0)])
def cc(controller,value,channel):return send([(0,175+check(channel,1,16),check(controller,0,119),check(value,0,127))])
tool('status','Check Maschine 3 windows and MIDI ports. Does not read project contents.',{},status)
tool('launch','Launch standalone Maschine 3.',{},launch)
tool('toggle_play','Post Space to foreground Maschine main window. Toggle only, avoid text fields and dialogs.',{},toggle_play)
tool('play_notes','Send up to 20 seconds of live MIDI, independent of transport.'+fmt,pattern,play)
tool('scene','Send program change to a configured scene or section slot.',dict(slot=integer(1,128),channel=integer(1,16)),scene)
tool('mapped_cc','Send a MIDI CC to a learned control.',dict(controller=integer(0,119),value=integer(0,127),channel=integer(1,16)),cc)
if __name__=='__main__':main()
