import subprocess, sys, argparse, os, json, threading, secrets, webbrowser, traceback, urllib.request, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
from engine import connect,scan,search,Semantic,archive_map,scan_archives
from storage import active_home, stats, stage, export, auto_backup, config_read, config_write, absolute
BASE=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'PhotoArchiveMapper'
HOME=BASE
TOKEN=secrets.token_urlsafe(32); lock=threading.Lock(); state_lock=threading.Lock()
state={'running':False,'message':'Готово','model_state':'not_loaded','model_message':'Модель не загружена'}; model=None

def start_operation(operation, data):
    global model
    with state_lock:
        if state.get('restart_required'): raise ValueError('Restart required')
        if state['running']: raise ValueError('Дождитесь завершения текущей операции')
        if operation=='model' and model is not None: return None
        state.update(running=True,storage_progress=None,storage_error=None,storage_action=data.get('action') if operation=='storage' else None,message='Начало операции')
        if operation=='model':
            state.update(model_state='loading',model_message='Скачивание и загрузка модели…' if data.get('download') else 'Загрузка модели из локального кэша…')
    def worker():
        global model
        try:
            with lock:
                if operation=='model':
                    model=Semantic(bool(data.get('download')))
                    with state_lock: state.update(model_state='ready',model_message='AI model ready — модель ИИ готова',message='Модель загружена')
                elif operation=='storage':
                    action=data['action']
                    if action in ('move','import'):
                        if action=='import' and not data.get('source','').strip(): raise ValueError('Enter an absolute path')
                        def progress(n):
                            with state_lock: state['storage_progress']=n
                        dest=stage(BASE,HOME,data['destination'],data.get('source') if action=='import' else None,progress)
                        with state_lock: state.update(restart_required=True,storage_destination=str(dest),message='Restart required')
                    elif action=='export':
                        path=export(HOME,data['directory'])
                        with state_lock: state['message']='Catalogue saved: '+str(path)
                    elif action=='settings':
                        c=config_read(BASE); new_backup=str(absolute(data['directory']))
                        if c.get('backup')!=new_backup: c.pop('last_backup',None)
                        c.update(backup=new_backup,automatic=bool(data['automatic'])); config_write(BASE,c)
                        auto_backup(BASE,HOME)
                        with state_lock: state['message']='Settings saved'
                    else: raise ValueError('Unknown operation')
                else:
                    roots=data.get('roots') or [data['root']]
                    if not isinstance(roots,list) or not all(isinstance(r,str) and r.strip() for r in roots): raise ValueError('Invalid archive paths')
                    def completed():
                        with state_lock: state['map_revision']=state.get('map_revision',0)+1
                    result=scan_archives(HOME,list(dict.fromkeys(roots)),model,lambda x:state.update(message=x),completed)
                    with state_lock: state['message']=json.dumps(result,ensure_ascii=False)
        except Exception as e:
            if operation=='model':
                traceback.print_exc()
                with state_lock:
                    state.update(model_state='unavailable',model_message='Модель недоступна. Если веса ещё не скачаны, используйте кнопку 1. Если компоненты ИИ не установлены, запустите install-ai-windows.bat. Подробности в startup.log.',message=str(e))
            else:
                with state_lock:
                    state['message']=str(e)
                    if operation=='storage': state['storage_error']=str(e)
        finally:
            with state_lock: state['running']=False
    thread=threading.Thread(target=worker,daemon=True)
    thread.start()
    return thread
class Handler(BaseHTTPRequestHandler):
    def send(self,data,kind='application/json',code=200):
        if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        p=urlparse(self.path); q=parse_qs(p.query)
        if p.path=='/':
            try: return self.send((Path(__file__).parent/'index.html').read_text(encoding='utf-8').replace('__TOKEN__',TOKEN).encode('utf-8'),'text/html; charset=utf-8')
            except Exception:
                traceback.print_exc(); return self.send(b'Interface loading failed. See startup.log.', 'text/plain; charset=utf-8',500)
        if self.headers.get('X-Token')!=TOKEN and not (p.path.startswith('/thumb/') and q.get('token')==[TOKEN]): return self.send({'error':'Forbidden'},code=403)
        try:
            if p.path=='/status':
                with state_lock: snapshot=state.copy()
                return self.send(snapshot)
            if p.path.startswith('/thumb/'):
                sha=p.path.split('/')[-1]; assert len(sha)==64 and all(c in '0123456789abcdef' for c in sha); return self.send((HOME/'thumbs'/f'{sha}.jpg').read_bytes(),'image/jpeg')
            if p.path=='/search':
                with state_lock:
                    if state['running']: return self.send({'error':'Дождитесь завершения текущей операции'},code=409)
                with lock: return self.send(search(HOME,q.get('q',[''])[0],model if q.get('mode')==['visual'] else None,min(500,max(1,int(q.get('limit',['100'])[0]))),q.get('curate')==['1'],q.get('scope',[''])[0])) if q.get('mode')!=['visual'] or model else self.send({'error':'Load the local AI model first'},code=400)
            if p.path=='/storage': return self.send(stats(BASE,HOME))
            if p.path=='/map': return self.send(archive_map(HOME))
            with connect(HOME) as db:
                if p.path=='/collections': return self.send([dict(r) for r in db.execute('SELECT name,count(*) count FROM collections GROUP BY name')])
                if p.path=='/collection': return self.send([dict(r) for r in db.execute('SELECT p.id,p.path,p.sha,p.status FROM photos p JOIN collections c ON p.id=c.photo_id WHERE c.name=?',(q.get('name',[''])[0],))])
            return self.send({'error':'Not found'},code=404)
        except Exception as e: return self.send({'error':str(e)},code=400)
    def do_POST(self):
        global model
        if self.headers.get('X-Token')!=TOKEN: return self.send({'error':'Forbidden'},code=403)
        try:
            n=int(self.headers.get('Content-Length','0')); assert 0<n<1000000; d=json.loads(self.rfile.read(n))
            if self.path=='/browse':
                if d.get('kind') not in ('folder','file'): raise ValueError('Invalid dialog')
                result=subprocess.run([sys.executable,str(Path(__file__).with_name('picker.py')),d['kind']],capture_output=True,check=True,encoding='utf-8')
                return self.send({'path':result.stdout.strip()})
            if self.path=='/open-home':
                if os.name!='nt': raise ValueError('Windows only')
                os.startfile(str(HOME)); return self.send({'ok':True})
            if self.path=='/save':
                with state_lock:
                    if state['running'] or state.get('restart_required'): raise ValueError('Restart required' if state.get('restart_required') else 'Дождитесь завершения текущей операции')
                with lock, connect(HOME) as db:
                    if state.get('restart_required'): raise ValueError('Restart required')
                    db.executemany('INSERT OR IGNORE INTO collections SELECT ?,id FROM photos WHERE id=?',[(d['name'],int(i)) for i in d['ids']]); return self.send({'ok':True})
            if self.path not in ['/scan','/model','/storage']: raise ValueError('Unknown operation')
            start_operation(self.path[1:],d); return self.send({'ok':True})
        except Exception as e: return self.send({'error':str(e)},code=400)
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765); parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args()
    HOME=active_home(BASE)
    connect(HOME).close()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    url=f'http://127.0.0.1:{args.port}'
    start_operation('model',{'download':False})
    def backup_loop():
        while True:
            try:
                with lock:
                    if not state.get('restart_required'): auto_backup(BASE,HOME)
            except Exception: traceback.print_exc()
            time.sleep(300)
    threading.Thread(target=backup_loop,daemon=True).start()
    def open_when_ready():
        for _ in range(30):
            try:
                with urllib.request.urlopen(url,timeout=2) as response:
                    if response.status==200:
                        webbrowser.open(url); return
            except Exception: time.sleep(0.5)
        print('Browser not opened: HTTP readiness check failed.',flush=True)
    print(url,flush=True)
    if not args.no_browser: threading.Thread(target=open_when_ready,daemon=True).start()
    server.serve_forever()
