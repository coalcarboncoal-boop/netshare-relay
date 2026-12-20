#!/usr/bin/env python3
import argparse,base64,json,os,select,socket,ssl,struct,time,urllib.parse

def ws_frame(obj):
 p=json.dumps(obj,separators=(',',':')).encode();k=os.urandom(4);n=len(p)
 if n<126:h=bytes([0x81,0x80|n])
 elif n<65536:h=bytes([0x81,0x80|126])+struct.pack('!H',n)
 else:h=bytes([0x81,0x80|127])+struct.pack('!Q',n)
 return h+k+bytes(x^k[i%4] for i,x in enumerate(p))
def exact(s,n):
 b=b''
 while len(b)<n:
  x=s.recv(n-len(b))
  if not x:raise ConnectionError('server disconnected')
  b+=x
 return b
def read_frame(s):
 h=exact(s,2);op=h[0]&15;n=h[1]&127
 if n==126:n=struct.unpack('!H',exact(s,2))[0]
 elif n==127:n=struct.unpack('!Q',exact(s,8))[0]
 p=exact(s,n)
 if h[1]&128:
  k=exact(s,4);p=bytes(x^k[i%4] for i,x in enumerate(p))
 return op,p
def connect(url,token):
 u=urllib.parse.urlparse(url);host=u.hostname;port=u.port or 443;path=(u.path.rstrip('/') or '')+'/tunnel?token='+urllib.parse.quote(token,safe='')
 raw=socket.create_connection((host,port),timeout=15);s=ssl.create_default_context().wrap_socket(raw,server_hostname=host);key=base64.b64encode(os.urandom(16)).decode();s.sendall(f'GET {path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: {key}\r\n\r\n'.encode());head=b''
 while b'\r\n\r\n' not in head:head+=s.recv(4096)
 if b' 101 ' not in head.split(b'\r\n',1)[0]:raise RuntimeError('WSS handshake rifiutato')
 return s
def main():
 ap=argparse.ArgumentParser(description='netshare: UDP-over-WSS Linux client')
 ap.add_argument('--server',default=os.getenv('NETSHARE_SERVER',''));ap.add_argument('--token',default=os.getenv('NETSHARE_TOKEN',''));ap.add_argument('--listen',type=int,default=0);ap.add_argument('--target',help='target fisso host:porta; omettere per destinazione dinamica');ap.add_argument('--kind',choices=['desktop','web','other'],default='other');a=ap.parse_args()
 if not a.server or not a.token:ap.error('mancano server/token')
 fixed=None
 if a.target:
  try:h,p=a.target.rsplit(':',1);fixed=(h,int(p))
  except:ap.error('--target deve essere host:porta')
 udp=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);udp.bind(('127.0.0.1',a.listen));lp=udp.getsockname()[1];s=connect(a.server,a.token);s.setblocking(False);next_ping=time.monotonic()+10
 mode='fisso '+a.target if fixed else 'dinamico (prefisso NSUDP1 host:porta\\n)';print(f'netshare attivo ({a.kind}) su UDP 127.0.0.1:{lp}, destinazione {mode}, keepalive attivo',flush=True)
 try:
  while True:
   now=time.monotonic()
   if now>=next_ping:s.sendall(ws_frame({'type':'ping','ts':int(now)}));next_ping=now+10
   r,_,_=select.select([udp,s],[],[],1)
   if udp in r:
    data,_=udp.recvfrom(65535);host,port=fixed if fixed else (None,None)
    if not fixed:
     if not data.startswith(b'NSUDP1 '):continue
     line,data=(data.split(b'\n',1)+[b''])[:2];dest=line[7:].decode().rsplit(':',1);host,port=dest[0],int(dest[1])
    s.sendall(ws_frame({'type':'udp','host':host,'port':port,'data':base64.b64encode(data).decode()}))
   if s in r:
    op,p=read_frame(s)
    if op==8:break
    if op==1:
     m=json.loads(p)
     if m.get('type')=='udp':udp.sendto(base64.b64decode(m['data']),('127.0.0.1',lp))
 finally:
  try:s.close()
  except:pass
  udp.close()
if __name__=='__main__':main()
