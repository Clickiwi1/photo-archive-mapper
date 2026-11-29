import sys, unittest, threading, tempfile, urllib.request, json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import main
class Startup(unittest.TestCase):
    def setUp(self):
        main.model=None
        main.state.update(running=False,message='',model_state='not_loaded',model_message='')
    def test_cache_ready(self):
        with patch.object(main,'Semantic') as factory:
            main.start_operation('model',{'download':False}).join(5)
            factory.assert_called_once_with(False)
            self.assertEqual(main.state['model_state'],'ready')
            self.assertFalse(main.state['running'])
            self.assertIsNone(main.start_operation('model',{'download':False}))
    def test_missing_cache_and_retry(self):
        with patch.object(main,'Semantic',side_effect=OSError('missing cache')) as factory, patch.object(main.traceback,'print_exc'):
            main.start_operation('model',{'download':False}).join(5)
            factory.assert_called_once_with(False)
            self.assertEqual(main.state['model_state'],'unavailable')
            self.assertFalse(main.state['running'])
        with patch.object(main,'Semantic') as factory:
            main.start_operation('model',{'download':True}).join(5)
            factory.assert_called_once_with(True)
            self.assertEqual(main.state['model_state'],'ready')
    def test_busy(self):
        gate=threading.Event()
        with patch.object(main,'Semantic',side_effect=lambda _:gate.wait(5)):
            t=main.start_operation('model',{'download':False})
            try:
                self.assertEqual(main.state['model_state'],'loading')
                with self.assertRaises(ValueError): main.start_operation('scan',{'root':'unused'})
            finally: gate.set(); t.join(5)
    def test_http_status(self):
        server=main.ThreadingHTTPServer(('127.0.0.1',0),main.Handler)
        t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
        try:
            url=f'http://127.0.0.1:{server.server_port}'
            with urllib.request.urlopen(url) as r: self.assertIn('modelstatus',r.read().decode())
            req=urllib.request.Request(url+'/status',headers={'X-Token':main.TOKEN})
            with urllib.request.urlopen(req) as r: self.assertEqual(json.load(r)['model_state'],'not_loaded')
        finally: server.shutdown(); server.server_close(); t.join(5)
