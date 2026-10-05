"""Explicitly launched loopback DEV service on 8766; separate controller state."""
import argparse,json,os
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from .control import StateStore,DevAuthProvider
def make_server(store,token,port=8766):
    auth=DevAuthProvider(token)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def reply(self,p,code=200):
            raw=json.dumps(p).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        def do_POST(self):
            try:
                if self.headers.get('Host') not in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'):raise PermissionError()
                auth.verify(self.headers.get('Authorization','').removeprefix('Bearer '))
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<2_800_000:raise ValueError()
                p=json.loads(self.rfile.read(n))
                if self.path=='/heartbeat':store.heartbeat(p);r={'ok':True}
                elif self.path=='/claim':r=store.claim(p['worker_id'])
                elif self.path=='/finish':store.finish(**p);r={'ok':True}
                elif self.path=='/jobs':r={'id':store.enqueue(p)}
                elif self.path=='/snapshot':r=store.snapshot()
                else:return self.reply({'error':'Not found'},404)
                self.reply(r)
            except PermissionError:self.reply({'error':'Unauthorized'},403)
            except Exception:self.reply({'error':'Rejected'},400)
    return ThreadingHTTPServer(('127.0.0.1',port),Handler)
def main():
    a=argparse.ArgumentParser();a.add_argument('--state',required=True);args=a.parse_args()
    token=os.environ.get('BAKAI_BRIDGE_TOKEN')
    if not token:raise SystemExit('BAKAI_BRIDGE_TOKEN required; never put it in Git')
    make_server(StateStore(args.state),token).serve_forever()
if __name__=='__main__':main()
