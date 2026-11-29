import sys, tempfile, unittest, zipfile, sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from storage import *
from engine import scan
from PIL import Image
class Storage(unittest.TestCase):
    def test_move_export_import_backup(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); base=p/'base'; images=p/'images'; images.mkdir(); f=images/'a.jpg'; Image.new('RGB',(10,10),'red').save(f); original=f.read_bytes()
            scan(base,images); dest=p/'new'; progress=[]; stage(base,base,str(dest),progress=progress.append); self.assertEqual(progress[0],0); self.assertEqual(progress[-1],100); self.assertEqual(progress,sorted(progress)); self.assertEqual(active_home(base),dest); self.assertTrue((base/'archive.sqlite').exists()); self.assertEqual(len(thumbs(dest)),1)
            package=export(dest,str(p/'exports')); imported=p/'import'; stage(base,dest,str(imported),str(package)); self.assertEqual(active_home(base),imported); self.assertEqual(len(thumbs(imported)),1)
            with connect(imported) as db: self.assertEqual(db.execute('SELECT count(*) FROM photos').fetchone()[0],1)
            auto_backup(base,imported); auto_backup(base,imported); backups=list((base/'backups').glob('*.sqlite')); self.assertEqual(len(backups),1); verify(backups[0]); stage(base,imported,str(p/'restore'),str(backups[0])); self.assertEqual(f.read_bytes(),original)
    def test_invalid_import_and_existing_folder(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); base=p/'base'; connect(base).close(); bad=p/'bad.zip'
            with zipfile.ZipFile(bad,'w') as z:z.writestr('../evil','bad')
            with self.assertRaises(ValueError):stage(base,base,str(p/'new'),str(bad))
            self.assertEqual(active_home(base),base); self.assertFalse((p/'new').exists())
            with self.assertRaises(ValueError):stage(base,base,str(base))
    def test_missing_drive_does_not_create_empty_database(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t); config_write(base,{'home':str(base/'missing')}); self.assertRaises(RuntimeError,active_home,base)
