"""Catalogue-only storage operations. Never remove or overwrite a source catalogue."""
import json, os, shutil, sqlite3, tempfile, zipfile, re
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing
from engine import connect

STAMP=lambda: datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
def config_read(base):
    p=base/'storage.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
def config_write(base,c):
    base.mkdir(parents=True,exist_ok=True)
    p=base/'storage.json.tmp'; p.write_text(json.dumps(c,ensure_ascii=False),encoding='utf-8'); os.replace(p,base/'storage.json')
def active_home(base):
    p=Path(config_read(base).get('home',str(base)))
    if p!=base and not (p/'archive.sqlite').is_file(): raise RuntimeError('Configured catalogue unavailable; reconnect its drive before starting.')
    return p

def dbcopy(src,dst):
    with closing(sqlite3.connect(src.as_uri()+'?mode=ro',uri=True)) as a, closing(sqlite3.connect(dst)) as b:
        a.backup(b)
    verify(dst)
def verify(p):
    with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
        if db.execute('PRAGMA quick_check').fetchone()[0]!='ok': raise ValueError('Catalogue integrity check failed')
        for table,cols in [('photos','id,path,root,size,mtime,sha,meta,status,model,vec,available'),('collections','name,photo_id')]: db.execute(f'SELECT {cols} FROM {table} LIMIT 0')
def thumbs(home):
    return [p for p in (home/'thumbs').glob('*.jpg') if re.fullmatch('[0-9a-f]{64}\\.jpg',p.name) and p.is_file() and not p.is_symlink()]
def stats(base,home):
    c=config_read(base); size=(home/'archive.sqlite').stat().st_size; ts=sum(p.stat().st_size for p in thumbs(home)); disk=shutil.disk_usage(home)
    return dict(home=str(home),pending=c.get('home',str(home)),database=size,thumbnails=ts,free=disk.free,backup=c.get('backup',str(base/'backups')),automatic=c.get('automatic',True),last_backup=c.get('last_backup',''))
def absolute(s):
    p=Path(s).expanduser()
    if not s.strip() or not p.is_absolute(): raise ValueError('Enter an absolute path')
    return p.resolve()
def stage(base,home,destination,source=None,progress=lambda n: None):
    progress(0)
    dest=absolute(destination)
    if dest.exists(): raise ValueError('Choose a new folder that does not exist')
    if dest==home or home in dest.parents or dest in home.parents: raise ValueError('Choose a separate catalogue folder')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix='.pam-stage-') as tmp:
        stage=Path(tmp)/'catalogue'; stage.mkdir(); (stage/'thumbs').mkdir()
        if source and absolute(source).suffix.lower()=='.sqlite':
            dbcopy(absolute(source),stage/'archive.sqlite')
            for p in thumbs(home): shutil.copy2(p,stage/'thumbs'/p.name)
        elif source:
            with zipfile.ZipFile(absolute(source)) as z:
                names=set(); total=0
                for item in z.infolist():
                    n=item.filename
                    if n in names or not (n=='archive.sqlite' or re.fullmatch(r'thumbs/[0-9a-f]{64}\.jpg',n)): raise ValueError('Invalid catalogue package')
                    names.add(n); total+=item.file_size
                    if total>shutil.disk_usage(stage).free: raise ValueError('Not enough disk space')
                if 'archive.sqlite' not in names: raise ValueError('Invalid catalogue package')
                for item in z.infolist():
                    with z.open(item) as a,(stage/item.filename).open('xb') as b: shutil.copyfileobj(a,b)
            verify(stage/'archive.sqlite')
        else:
            files=thumbs(home)
            dbcopy(home/'archive.sqlite',stage/'archive.sqlite')
            progress(10)
            total=sum(p.stat().st_size for p in files); done=0
            for p in files:
                shutil.copy2(p,stage/'thumbs'/p.name)
                done+=p.stat().st_size
                progress(10+int(85*done/max(1,total)))
            progress(95)
        # Unique destination; no existing catalogue overwritten.
        if dest.exists(): raise ValueError('Choose a new folder that does not exist')
        stage.rename(dest)
    c=config_read(base); c['home']=str(dest); config_write(base,c)
    progress(100)
    return dest

def export(home,directory):
    d=absolute(directory); d.mkdir(parents=True,exist_ok=True)
    target=d/f'photo-catalogue-{STAMP()}.zip'
    with tempfile.TemporaryDirectory(dir=d) as t:
        db=Path(t)/'archive.sqlite'; dbcopy(home/'archive.sqlite',db)
        p=Path(t)/'package.zip'
        with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,allowZip64=True) as z:
            z.write(db,'archive.sqlite')
            for f in thumbs(home): z.write(f,'thumbs/'+f.name)
        os.replace(p,target)
    return target

def auto_backup(base,home):
    c=config_read(base); today=datetime.now(timezone.utc).date().isoformat()
    if not c.get('automatic',True) or c.get('last_backup','').startswith(today): return
    d=absolute(c.get('backup',str(base/'backups'))); d.mkdir(parents=True,exist_ok=True)
    target=d/f'auto-{STAMP()}.sqlite'; tmp=target.with_suffix('.tmp')
    try: dbcopy(home/'archive.sqlite',tmp); os.replace(tmp,target)
    finally: tmp.unlink(missing_ok=True)
    c['last_backup']=datetime.now(timezone.utc).isoformat(); config_write(base,c)
