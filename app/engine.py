from datetime import datetime, timezone
import os, sqlite3, hashlib, json, io, stat
from pathlib import Path
from PIL import Image, ImageOps, ExifTags
import numpy as np
EXT=set('.jpg .jpeg .png .tif .tiff .webp .bmp .gif .heic .heif .cr2 .cr3 .nef .arw .raf .orf .rw2 .dng .psd'.split())
RAW=set('.cr2 .cr3 .nef .arw .raf .orf .rw2 .dng'.split())
MODEL='google/siglip2-base-patch16-224'
def connect(home):
    home=Path(home); home.mkdir(parents=True,exist_ok=True); (home/'thumbs').mkdir(exist_ok=True)
    db=sqlite3.connect(home/'archive.sqlite',timeout=30); db.row_factory=sqlite3.Row
    db.executescript('''CREATE TABLE IF NOT EXISTS photos(id INTEGER PRIMARY KEY,path TEXT UNIQUE,root TEXT,size INTEGER,mtime INTEGER,sha TEXT,meta TEXT,status TEXT,model TEXT,vec BLOB,available INTEGER DEFAULT 1); CREATE TABLE IF NOT EXISTS collections(name TEXT,photo_id INTEGER,PRIMARY KEY(name,photo_id)); CREATE INDEX IF NOT EXISTS sha_idx ON photos(sha);'''); db.execute('CREATE TABLE IF NOT EXISTS archives(root TEXT PRIMARY KEY, last_scan TEXT, outcome TEXT)')
    db.commit(); return db

def linked(p):
    s=p.lstat(); return p.is_symlink() or bool(getattr(s,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024))
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def decode(p):
    if p.suffix.lower() in RAW:
        import rawpy
        with rawpy.imread(str(p)) as r:
            try:
                t=r.extract_thumb(); im=Image.open(io.BytesIO(t.data)) if t.format==rawpy.ThumbFormat.JPEG else Image.fromarray(t.data)
            except rawpy.LibRawNoThumbnailError: im=Image.fromarray(r.postprocess(half_size=True))
            return im.convert('RGB'),{}
    if p.suffix.lower() in {'.heic','.heif'}:
        import pillow_heif; pillow_heif.register_heif_opener()
    with Image.open(p) as im:
        ex=im.getexif(); meta={ExifTags.TAGS.get(k,str(k)):str(v) for k,v in ex.items() if not isinstance(v,bytes)}
        try: meta.update({ExifTags.TAGS.get(k,str(k)):str(v) for k,v in ex.get_ifd(34665).items() if not isinstance(v,bytes)})
        except Exception: pass
        meta.update(width=im.width,height=im.height); return ImageOps.exif_transpose(im).convert('RGB'),meta
class Semantic:
    def __init__(self,download=False):
        import torch
        from transformers import AutoModel,AutoProcessor
        self.torch=torch; self.device='cuda' if torch.cuda.is_available() else 'cpu'
        self.processor=AutoProcessor.from_pretrained(MODEL,local_files_only=not download)
        self.model=AutoModel.from_pretrained(MODEL,local_files_only=not download).to(self.device).eval()
    def encode(self,im=None,query=None):
        kwargs={'images':[im]} if im is not None else {'text':[query],'padding':'max_length','truncation':True}
        batch=self.processor(**kwargs,return_tensors='pt').to(self.device)
        with self.torch.inference_mode():
            out=self.model.get_image_features(**batch) if im is not None else self.model.get_text_features(**batch)
            if not self.torch.is_tensor(out): out=out.pooler_output
            v=out[0].float().cpu().numpy(); return (v/max(np.linalg.norm(v),1e-12)).astype('float32')
def scan(home,root,semantic=None,progress=lambda x:None):
    home=Path(home).resolve(); root=Path(root).absolute()
    if linked(root) or not root.is_dir(): raise ValueError('Root must be an accessible real directory')
    root=root.resolve();
    if root==home or home in root.parents or any((p/'archive.sqlite').is_file() and (p/'thumbs').is_dir() for p in [root,*root.parents]): raise ValueError("Cannot scan application data")
    db=connect(home); seen=set(); errors=[]; count=0
    try:
        for folder,dirs,files in os.walk(root,followlinks=False,onerror=lambda e:errors.append(str(e))):
            def safe_dir(d):
                p=Path(folder)/d
                try: return not linked(p) and p.resolve()!=home and not ((p/'archive.sqlite').is_file() and (p/'thumbs').is_dir()) and d not in {'$Recycle.Bin','System Volume Information','.git'}
                except OSError as e: errors.append(str(e)); return False
            dirs[:]=[d for d in dirs if safe_dir(d)]
            for f in files:
                p=Path(folder)/f
                if p.suffix.lower() not in EXT: continue
                try:
                    if linked(p): continue
                    s=p.stat(); path=str(p); seen.add(path); old=db.execute('SELECT * FROM photos WHERE path=?',(path,)).fetchone()
                    if old and old['size']==s.st_size and old['mtime']==s.st_mtime_ns and old['status']=='ok' and (home/'thumbs'/f"{old['sha']}.jpg").is_file() and (semantic is None or old['model']==MODEL):
                        db.execute('UPDATE photos SET available=1 WHERE id=?',(old['id'],)); continue
                    sha=digest(p); meta={}; vec=None; status='ok'
                    try:
                        im,meta=decode(p); im.thumbnail((640,640)); im.save(home/'thumbs'/f'{sha}.jpg',quality=85)
                        if semantic: vec=semantic.encode(im=im).tobytes()
                    except Exception as e: status='decode/index error: '+str(e); errors.append(f'{p}: {e}')
                    if p.stat().st_mtime_ns!=s.st_mtime_ns or p.stat().st_size!=s.st_size: errors.append(f'Changed during scan: {p}'); continue
                    db.execute('''INSERT INTO photos(path,root,size,mtime,sha,meta,status,model,vec,available) VALUES(?,?,?,?,?,?,?,?,?,1) ON CONFLICT(path) DO UPDATE SET root=excluded.root,size=excluded.size,mtime=excluded.mtime,sha=excluded.sha,meta=excluded.meta,status=excluded.status,model=excluded.model,vec=excluded.vec,available=1''',(path,str(root),s.st_size,s.st_mtime_ns,sha,json.dumps(meta,ensure_ascii=False),status,MODEL if vec else None,vec)); count+=1
                    if count%20==0: db.commit(); progress(f'Indexed {count}')
                except Exception as e: errors.append(f'{p}: {e}')
        if not errors:
            for row in db.execute('SELECT id,path FROM photos WHERE root=?',(str(root),)):
                if row['path'] not in seen: db.execute('UPDATE photos SET available=0 WHERE id=?',(row['id'],))
        db.commit(); return {'indexed':count,'seen':len(seen),'errors':errors}
    finally: db.close()
def archive_map(home):
    db=sqlite3.connect(Path(home)/'archive.sqlite',timeout=30); db.row_factory=sqlite3.Row
    try:
        rows=[dict(r) for r in db.execute('SELECT root,last_scan,outcome FROM archives UNION ALL SELECT DISTINCT root,NULL,NULL FROM photos WHERE root IS NOT NULL AND root NOT IN (SELECT root FROM archives) ORDER BY root')]
        photos=[dict(r) for r in db.execute('SELECT path,size FROM photos')]
    finally: db.close()
    for row in rows:
        root=row['root']; subset=[p for p in photos if within(p['path'],root)]
        row.update(count=len(subset),bytes=sum(p['size'] for p in subset),online=Path(root).is_dir(),drive=str(Path(root).anchor))
    drives={r['drive'] for r in rows if r['drive']}
    if os.name=='nt':
        import ctypes
        mask=ctypes.windll.kernel32.GetLogicalDrives()
        drives.update(chr(65+i)+':\\' for i in range(26) if mask & (1<<i))
    return {'archives':rows,'total':len(photos),'drives':[{'path':d,'online':Path(d).is_dir()} for d in sorted(drives)]}

def within(path,root):
    try: return os.path.commonpath([os.path.normcase(path),os.path.normcase(root)])==os.path.normcase(os.path.normpath(root))
    except ValueError: return False

def scan_archives(home,roots,semantic=None,progress=lambda x:None,completed=lambda:None):
    results=[]
    for raw in roots:
        root=str(Path(raw).absolute())
        try:
            result=scan(home,root,semantic,progress)
            root=str(Path(root).resolve())
            outcome='partial' if result['errors'] else 'ok'
            with connect(home) as db:
                db.execute('INSERT OR REPLACE INTO archives VALUES(?,?,?)',(root,datetime.now(timezone.utc).isoformat(),outcome))
        except Exception as e:
            result={'indexed':0,'seen':0,'errors':[str(e)]}
            with connect(home) as db: db.execute('INSERT OR IGNORE INTO archives(root) VALUES(?)',(root,))
        results.append(dict(result,root=root)); completed()
    return {'indexed':sum(r['indexed'] for r in results),'seen':sum(r['seen'] for r in results),'errors':[r['root']+': '+e for r in results for e in r['errors']]}

def search(home,query='',semantic=None,limit=100,curate=False,scope=''):
    db=connect(home)
    try:
        rows=db.execute('SELECT * FROM photos').fetchall(); q=semantic.encode(query=query) if semantic and query.strip() else None; found=[]
        for r in rows:
            if scope and not within(r['path'],scope): continue
            if q is not None:
                if r['model']!=MODEL or not r['vec']: continue
                v=np.frombuffer(r['vec'],dtype='float32'); score=float(v@q) if v.shape==q.shape else -1
            else:
                if query.strip() and not all(t.casefold() in (r['path']+' '+r['meta']).casefold() for t in query.split()): continue
                score=0
            item={k:r[k] for k in r.keys() if k!='vec'}; item['meta']=json.loads(item['meta']); item['score']=score; item['online']=bool(r['available'] and Path(r['path']).is_file()); found.append(item)
        found.sort(key=lambda r:(-r['score'],r['path']))
        if curate:
            used=set(); found=[r for r in found if not (r['sha'] in used or used.add(r['sha']))]
        return found[:limit]
    finally: db.close()
