import http.server,os,sys,threading
root=sys.argv[1];out=sys.argv[2];os.makedirs(out,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=root,**k)
    def log_message(s,*a): pass
    def do_POST(s):
        n=int(s.headers.get('Content-Length',0));b=s.rfile.read(n)
        if s.path.startswith('/frame'):
            i=int(s.path.split('i=')[1]);open(os.path.join(out,'f%05d.jpg'%i),'wb').write(b)
            if i%30==0: print('frame',i,flush=True)
        elif s.path=='/log':
            print('LOG',b.decode(errors='replace'),flush=True)
        elif s.path=='/done':
            open(os.path.join(out,'DONE'),'w').write('1');print('done',flush=True)
        s.send_response(200);s.send_header('Content-Length','0');s.end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
