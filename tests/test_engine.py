import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from engine import scan,search,digest,connect,MODEL
from PIL import Image
import numpy as np
class Fake:
    def encode(self,im=None,query=None): return np.array([1,0],dtype='float32')
class Engine(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'Фото';root.mkdir();home=Path(t)/'index';p=root/'bird.jpg';Image.new('RGB',(30,20)).save(p);sha=digest(p);(root/'copy.jpg').write_bytes(p.read_bytes());side=root/'bird.xmp';side.write_text('original'); self.assertEqual(scan(home,root,Fake())['indexed'],2);self.assertEqual(scan(home,root,Fake())['indexed'],0);self.assertEqual(digest(p),sha);self.assertEqual(side.read_text(),'original');self.assertEqual(len(search(home,'bird')),1);self.assertEqual(len(search(home,'birds',Fake())),2);self.assertEqual(len(search(home,'birds',Fake(),curate=True)),1);p.unlink();scan(home,root,Fake());self.assertFalse(next(x for x in search(home) if x['path']==str(p))['online'])
    def test_corrupt(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'photos';root.mkdir();(root/'bad.jpg').write_bytes(b'bad');home=Path(t)/'index';self.assertTrue(scan(home,root)['errors']);self.assertIn('error',search(home)[0]['status'])
if __name__=='__main__': unittest.main()
