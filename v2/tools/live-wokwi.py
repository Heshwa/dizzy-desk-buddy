"""Local control surface for the official Wokwi CLI's stdio MCP server. Standard library only."""
import json, os, shutil, subprocess, time, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.request import urlopen
from collections import deque

root=Path(__file__).resolve().parents[1]
project=root/'hardware/wokwi'
host='127.0.0.1:19787'
origin='http://'+host
events=deque(maxlen=100)
held=set()
process=None
seq=0

def rpc(method, params, notify=False):
    global seq
    seq+=1
    request=dict(jsonrpc='2.0',method=method,params=params)
    if process.poll() is not None:raise RuntimeError('Wokwi session ended')
    if not notify:request['id']=seq
    process.stdin.write(json.dumps(request)+'\n')
    process.stdin.flush()
    while not notify:
        result=json.loads(process.stdout.readline())
        if result.get('id')==seq:return result['result']

def wokwi(name,**args):
    result=rpc('tools/call',dict(name='wokwi_'+name,arguments=args))
    if result.get('isError'): raise RuntimeError('Wokwi command failed')
    return result['content'][0]['text']

def reset():
    global process
    if process and process.poll() is None:
        process.terminate()
        try:process.wait(timeout=5)
        except subprocess.TimeoutExpired:process.kill();process.wait()
    cli=os.getenv('WOKWI_CLI') or shutil.which('wokwi-cli') or str(root/'.work/wokwi-cli')
    env=os.environ.copy()
    token=root.parent/'wokwi-token'
    if token.exists() and not env.get('WOKWI_CLI_TOKEN'):env['WOKWI_CLI_TOKEN']=token.read_text().strip()
    process=subprocess.Popen([cli,'mcp','-q',str(project)],env=env,text=True,stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    rpc('initialize',dict(protocolVersion='2025-06-18',capabilities={},clientInfo=dict(name='Dizzy',version='1')))
    rpc('notifications/initialized',{},True)
    if 'started successfully' not in wokwi('start_simulation'):raise RuntimeError('Check Wokwi CLI and local configuration')
    held.clear()
    events.clear()

def status():
    data=json.loads(wokwi('get_status'))
    log=wokwi('read_serial',clear=True)
    if log and not log.startswith('No serial'):
        events.extend(row[:180] for row in log.splitlines() if row and not row.startswith('No data'))
    return dict(connected=data['running'] and data['connected'],seconds=round(data['nanos']/1e9,2),
                held=sorted(held),events=list(events))

def control(i):
    def press(value):
        wokwi('set_control',partId='button'+str(i),control='pressed',value=value)
    if i in held:
        press(0)
        held.remove(i)
    elif i in (7,8,9):
        press(1)
        held.add(i)
    else:
        start=json.loads(wokwi('get_status'))['nanos']
        press(1)
        try:
            end=time.monotonic()+6
            while time.monotonic()<end:
                time.sleep(.09)
                if json.loads(wokwi('get_status'))['nanos']-start>=400000000:break
        finally:press(0)

class Panel(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,data,mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get('Host')!=host:return self.send_error(403)
        if self.path=='/':self.send(Path(__file__).with_suffix('.html').read_bytes(),'text/html')
        elif self.path=='/diagram':self.send((project/'diagram.json').read_bytes())
        elif self.path=='/status':self.update()
        else:self.send_error(404)

    def do_POST(self):
        if self.headers.get('Host')!=host or self.headers.get('Origin')!=origin:return self.send_error(403)
        if self.path not in ['/reset']+['/'+str(i) for i in range(10)]:return self.send_error(400)
        self.update(self.path)

    def update(self,action=None):
        try:
            if action=='/reset':reset()
            elif action:control(int(action[1:]))
            data=status()
        except Exception:data={'connected':False}
        self.send(json.dumps(data).encode())

if __name__=='__main__':
    try:
        server=HTTPServer(('127.0.0.1',19787),Panel)
    except OSError:
        if b'Dizzy' not in urlopen(origin,timeout=5).read():raise
        webbrowser.open(origin)
    else:
        try:
            reset()
            print('Dizzy live at',origin,' • Control-C to quit',flush=True)
            if not os.getenv('DIZZY_NO_BROWSER'):webbrowser.open(origin)
            server.serve_forever()
        finally:
            if process and process.poll() is None:process.terminate()
            server.server_close()
