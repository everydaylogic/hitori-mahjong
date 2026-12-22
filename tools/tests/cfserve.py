# 使い方: cfserve.py フォルダ ポート cf|plain [ベースパス]   cf: /index.html → / に308転送(Cloudflare Pages相当)
import sys,os,http.server
root,port,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3];base=sys.argv[4] if len(sys.argv)>4 else '/'
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=root,**k)
    def do_GET(s):
        p,_,q=s.path.partition('?')
        if not p.startswith(base):s.send_error(404);return
        if mode=='cf' and p.endswith('/index.html'):
            s.send_response(308);s.send_header('Location',p[:-10]+(('?'+q) if q else ''));s.send_header('Content-Length','0');s.end_headers();return
        s.path='/'+p[len(base):]+(('?'+q) if q else '');super().do_GET()
    def log_message(s,*a):pass
http.server.ThreadingHTTPServer.allow_reuse_address=True
http.server.ThreadingHTTPServer(('',port),H).serve_forever()
