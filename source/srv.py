import http.server,os,sys
os.chdir(os.environ.get('OUT','../site/'))
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(s):
        p=s.path.split('?')[0]
        if p!='/' and not os.path.exists('.'+p) and os.path.exists('.'+p+'.html'): s.path=p+'.html'
        super().do_GET()
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def log_message(s,*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
