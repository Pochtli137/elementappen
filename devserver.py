import sys, os
sys.path.insert(0, '' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'api') + '')
from http.server import HTTPServer
import heat
class H(heat.handler):
    def do_GET(self):
        if self.path.startswith('/api/heat'): return super().do_GET()
        p=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public', 'index.html')
        b=open(p,'rb').read(); self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
HTTPServer(('127.0.0.1',8765),H).serve_forever()
