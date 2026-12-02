import json, os, secrets, random, threading, math, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
rooms={}; lock=threading.RLock(); root=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<100000: raise ValueError('Invalid request size')
   d=json.loads(self.rfile.read(n)); action=self.path.split('/')[-1]
   with lock: result=self.action(action,d)
   self.reply(200,result)
  except (ValueError,KeyError,TypeError) as e: self.reply(400,{'error':str(e)})
 def reply(self,status,data):
  b=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def action(self,a,d):
  if a in ('create','join'):
   name=str(d.get('name','')).strip()
   if not 1<=len(name)<=30: raise ValueError('Enter a name (1–30 characters).')
   if a=='create':
    size=d['size']; cat=d['catalog'];
    if size not in (2,3,4) or len(cat)!=28 or len({x['id'] for x in cat})!=28: raise ValueError('Invalid room configuration.')
    fs=['GF','F1','F2','F3']; rng=random.SystemRandom(); selected=[rng.choice([x for x in cat if x['f']==f]) for f in fs];selected+=rng.sample([x for x in cat if x not in selected],2);rng.shuffle(selected)
    code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
    while code in rooms: code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(6))
    rooms[code]={'size':size,'phase':'waiting','targets':[x['id'] for x in selected],'players':[]}
   else: code=d['code']
   r=rooms.get(code)
   if not r or r['phase']!='waiting' or len(r['players'])>=r['size']: raise ValueError('Room not found, already started or full.')
   if any(p['name'].casefold()==name.casefold() for p in r['players']): raise ValueError('Choose a different name.')
   token=secrets.token_urlsafe(24);p={'name':name,'token':token,'host':not r['players'],'result':None,'left':False};r['players'].append(p);return {'code':code,'token':token,'room':self.view(r,p)}
  code=d['code'];r=rooms.get(code)
  if not r: raise ValueError('Room expired.')
  p=next((p for p in r['players'] if p['token']==d['token']),None)
  if not p: raise ValueError('Invalid session.')
  if a=='start':
   if not p['host'] or r['phase']!='waiting' or len(r['players'])!=r['size']: raise ValueError('Only the host can start a full room.')
   r['phase']='started';r['started_at']=time.monotonic()
  elif a=='finish':
   if r['phase']!='started' or p['left']: raise ValueError('Invalid finish.')
   if 'elapsed' not in p:p['elapsed']=int(time.monotonic()-r['started_at'])
  elif a=='result':
   c=d['correct'];dist=d['distance'];entered=d['entered']
   if r['phase']!='started' or p['left'] or type(c)!=int or not 0<=c<=6 or not isinstance(dist,(int,float)) or not math.isfinite(dist) or dist<0: raise ValueError('Invalid result.')
   if not isinstance(entered,(int,float)) or not math.isfinite(entered) or entered<0:raise ValueError('Invalid submitted distance.')
   if 'elapsed' not in p:raise ValueError('Finish the shopping journey before submitting the report.')
   if p['result'] is None:p['result']={'correct':c,'distance':round(dist,6),'difference':round(abs(entered-math.floor(dist+0.5)),6),'seconds':p['elapsed']}
  elif a=='leave':
   if r['phase']=='waiting':
    r['players'].remove(p)
    if not r['players']:rooms.pop(code,None);return {}
    if p['host']:r['players'][0]['host']=True
   elif not p['result']:p['left']=True
  elif a!='state':raise ValueError('Unknown action.')
  return self.view(r,p)
 def view(self,r,me):
  scores=sorted([p for p in r['players'] if p['result']],key=lambda p:(-p['result']['correct'],p['result']['difference'],p['result']['seconds'])); ranks={}; prev=None
  for i,p in enumerate(scores,1):
   key=(p['result']['correct'],p['result']['difference'],p['result']['seconds']);rank=i if key!=prev else rank;ranks[p['token']]=rank;prev=key
  ordered=scores+[p for p in r['players'] if not p['result']]
  return {'size':r['size'],'phase':r['phase'],'targets':r['targets'] if r['phase']=='started' else [],'isHost':me['host'],'elapsed_ms':int((time.monotonic()-r['started_at'])*1000) if r['phase']=='started' else None,'my_finished_seconds':me.get('elapsed'),'players':[{**{k:p[k] for k in ('name','host','result','left')},'rank':ranks.get(p['token']),'isMe':p is me,'finished_seconds':p.get('elapsed')} for p in ordered]}
if __name__=='__main__':
 port=int(os.environ.get('PORT','8080'));print(f'GO SHOPPING! server on port {port}',flush=True);ThreadingHTTPServer(('0.0.0.0',port),partial(Handler,directory=str(root))).serve_forever()
