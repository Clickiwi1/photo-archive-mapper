import sys,tempfile,unittest,shutil
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from engine import scan_archives,archive_map,search,connect,scan,digest
class Archives(unittest.TestCase):
    def test_queue_scope_offline_overlap(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); home=base/'db'; a=base/'a'; b=base/'b'; sub=a/'sub'; sub.mkdir(parents=True); b.mkdir()
            for p in [sub/'one.jpg',b/'two.jpg']: Image.new('RGB',(20,20),'red').save(p)
            original=digest(sub/'one.jpg'); revisions=[]
            result=scan_archives(home,[str(a),str(b),str(sub)],completed=lambda:revisions.append(1))
            self.assertEqual(len(revisions),3); self.assertFalse(result['errors']); m=archive_map(home); self.assertEqual(m['total'],2); self.assertEqual(len(m['archives']),3); self.assertTrue(all(r['last_scan'] for r in m['archives']))
            self.assertEqual(len(search(home,scope=str(a))),1); self.assertEqual(len(search(home,scope=str(b))),1); self.assertEqual(digest(sub/'one.jpg'),original)
            shutil.rmtree(b); result=scan_archives(home,[str(b),str(a)]); self.assertTrue(result['errors']); self.assertEqual(archive_map(home)['total'],2); self.assertFalse(next(r for r in archive_map(home)['archives'] if r['root']==str(b))['online']); self.assertEqual(len(search(home)),2)
    def test_old_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); a=base/'a'; a.mkdir(); Image.new('RGB',(10,10)).save(a/'a.jpg'); scan(base/'db',a); m=archive_map(base/'db'); self.assertEqual(m['total'],1); self.assertIsNone(m['archives'][0]['last_scan'])
