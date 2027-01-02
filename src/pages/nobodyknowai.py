#!/usr/bin/env python3
'''NobodyKnows AI | Ubuntu installer and server. Run python3 nobodyknows.py install as root.'''
import sys
from pathlib import Path
HTML = r'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>NobodyKnows AI</title>
<style>
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 25% 0,#123044,transparent 65%),#060c14;color:#ecf7ff;font:15px/1.6 system-ui;min-height:100vh}
main{width:min(1040px,92%);margin:auto;padding:6vh 0}header,form{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header{padding-bottom:20px;border-bottom:1px solid #325061}h1{font-size:22px;flex:1}small,strong{color:#7aead0;letter-spacing:1px}section{border:1px solid #284155;background:#0b1724eb;padding:24px;border-radius:16px;margin:20px 0}h2{margin:0 0 16px}button,input{background:#122738;color:#fff;border:1px solid #42617a;border-radius:8px;padding:12px;font:inherit}input{flex:1;min-width:140px}button{background:#80f0d1;color:#052338;font-weight:bold;cursor:pointer}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}p{white-space:pre-wrap;overflow-wrap:anywhere;color:#c1d5e2}#err{color:#ffbf86}#answer{border-left:2px solid #68dbcc;padding-left:14px} @media(max-width:700px){.grid{display:block}}
</style>
<main><header><strong>●─●─●</strong><h1>NobodyKnows AI</h1><small id=state>PRIVATE MAINFRAME</small><button hidden id=leave>Disconnect</button></header>
<section id=login><h2>Join the Mainframe</h2><form id=join><input type=password required id=key autocomplete=off placeholder="Your private access key"><button>Connect</button></form><p>Ask the server owner for a personal key. Keep this tab open to remain online.</p></section>
<p id=err role=alert></p>
<div hidden id=desk><section><small>MAINFRAME / QUESTIONS</small><h2>Ask NobodyKnows</h2><p>Approved processing computers can see submitted questions. Keep private information out.</p><form id=ask><input id=q required maxlength=500 placeholder="Ask a question"><button id=send>Ask</button></form><p aria-live=polite id=answer></p></section>
<div class=grid><section><h2>Participants</h2><p id=people></p></section><section><h2>Discord channels</h2><small id=discord></small><p id=channels></p></section></div>
<section><h2>Recent connections</h2><p id=events></p></section></div></main>
<script>
const $=id=>document.getElementById(id)
let token='',generation=0
function reset(){generation++;token='';$('desk').hidden=$('leave').hidden=true;$('login').hidden=false;$('state').textContent='PRIVATE MAINFRAME';for(let k of ['people','events','channels','answer'])$(k).textContent='';$('q').value=''}
async function call(op,d={}){
 const r=await fetch('/api/'+op,{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify(d)})
 if(r.status===401)throw Error('Invalid or revoked key.')
 if(!r.ok)throw Error('Request failed. Try again.')
 return r.json()
}
async function sync(){
 if(!token)return
 const id=generation
 try{
 const s=await call('status');if(id!==generation)return
 $('login').hidden=true;$('desk').hidden=$('leave').hidden=false
 $('state').textContent='● '+s.you;$('err').textContent=''
 $('people').textContent=s.devices.map(d=>(d.online?'🟢 ':'⚪ ')+d.name).join('\n')
 $('discord').textContent=s.discord+' · '+s.day
 $('channels').textContent=s.channels.map(c=>'#'+c.name+' · '+c.count+' today').join('\n')||'No channels enabled'
 $('events').textContent=s.events.map(([t,n,v])=>new Date(t*1000).toLocaleString()+'   '+n+' · '+v).join('\n')
 }catch(e){if(id===generation){reset();$('err').textContent=e.message}}
}
$('join').onsubmit=e=>{e.preventDefault();if(!isSecureContext){$('err').textContent='Use HTTPS or localhost.';return}generation++;token=$('key').value.trim();$('key').value='';sync()}
$('leave').onclick=()=>{call('leave').catch(()=>{});reset()}
$('ask').onsubmit=async e=>{
 e.preventDefault();const id=generation;$('send').disabled=true;$('answer').textContent='Checking notes or waiting up to 85 seconds for an authorized computer…'
 try{const s=await call('ask',{q:$('q').value});if(generation===id)$('answer').textContent=s.answer}
 catch(e){if(generation===id)$('answer').textContent=e.message}
 finally{$('send').disabled=false}
}
setInterval(sync,15000)
</script></html>
'''
REQUIREMENTS = r'''aiohttp==3.14.5
discord.py==2.7.1
'''
INSTALL = r'''#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID == 0 ]] || { echo 'Run sudo bash install.sh';exit 1; }
. /etc/os-release
[[ $ID == ubuntu && -d /run/systemd/system ]] || { echo 'Requires Ubuntu Server with systemd';exit 1; }
app=/opt/nobodyknows-fresh
if [[ ! -f $app/.managed ]]; then
 for p in "$app" /etc/nobodyknows-fresh /var/lib/nobodyknows-fresh /usr/local/bin/nkctl /etc/systemd/system/nobodyknows-fresh.service; do
  [[ ! -e $p ]] || { echo "Existing path $p. Stopped to preserve it.";exit 1; }
 done
 ! id nkfresh >/dev/null 2>&1 || { echo 'Existing nkfresh user'; exit 1; }
fi
export PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
apt-get update
apt-get install -y python3 python3-venv ca-certificates curl
python3 -c 'import sys;assert sys.version_info >= (3,10), "Use Ubuntu 22.04 or newer"'
if ! systemctl is-active --quiet nobodyknows-fresh;then
 python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",8790));s.close()'
fi
install -d -m 755 "$app"
touch "$app/.managed"
id nkfresh >/dev/null 2>&1 || useradd --system --user-group --home-dir /var/lib/nobodyknows-fresh --shell /usr/sbin/nologin nkfresh
install -d -m 700 /etc/nobodyknows-fresh
python3 -m venv "$app/venv"
"$app/venv/bin/python" -m pip install --only-binary=:all: -r requirements.txt
"$app/venv/bin/python" -m pip check
"$app/venv/bin/python" -B test.py
install -m 644 main.py index.html "$app/"
install -m 755 nkctl /usr/local/bin/nkctl
install -m 644 nobodyknows-fresh.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable nobodyknows-fresh
systemctl restart nobodyknows-fresh
curl -fsS --retry 10 --retry-connrefused --retry-delay 1 http://127.0.0.1:8790/health
echo
echo 'Local server ready. No firewall rules changed. Run nkctl status.'
'''
CONTROL = r'''#!/bin/bash
set -eu
service=nobodyknows-fresh
if [ "$(id -u)" != 0 ];then echo "Use sudo nkctl";exit 1;fi
case "${1:-}" in
discord)
 read -rp 'Discord server ID: ' guild
 read -rp 'Owner Discord user ID: ' owner
 read -rsp 'Bot token (hidden): ' token; echo
 [[ $guild =~ ^[0-9]{15,22}$ && $owner =~ ^[0-9]{15,22}$ && $token =~ ^[a-zA-Z0-9._-]{30,256}$ ]] || { echo 'Invalid input';exit 1; }
 umask 077
 printf 'NK_TOKEN=%s\nNK_GUILD=%s\nNK_OWNER=%s\n' "$token" "$guild" "$owner" > /etc/$service/settings
 systemctl restart "$service";;
discord-off) : >/etc/$service/settings;systemctl restart "$service";;
status|note|worker|invite|revoke) exec runuser -u nkfresh -- /opt/$service/venv/bin/python -B /opt/$service/main.py "$@";;
*) echo 'sudo nkctl status | invite NAME | worker NAME | revoke NAME | note TITLE TEXT | discord | discord-off';;
esac
'''
UNIT = r'''[Unit]
Description=NobodyKnows AI Mainframe
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
User=nkfresh
Group=nkfresh
WorkingDirectory=/opt/nobodyknows-fresh
EnvironmentFile=-/etc/nobodyknows-fresh/settings
ExecStart=/opt/nobodyknows-fresh/venv/bin/python -B main.py serve
Restart=on-failure
RestartSec=6
StateDirectory=nobodyknows-fresh
StateDirectoryMode=0700
UMask=0077
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ProtectKernelTunables=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
[Install]
WantedBy=multi-user.target
'''
TEST = r'''import asyncio,os,tempfile,secrets
from aiohttp.test_utils import TestClient,TestServer
import main as m
async def test():
    with tempfile.TemporaryDirectory() as folder:
        os.environ.pop('NK_TOKEN',None)
        m.DATA=m.Path(folder);m.init()
        token=secrets.token_urlsafe(32)
        m.DB.execute('insert into devices(name,digest) values(?,?)',('Demo',m.digest(token)))
        auth={'Authorization':'Bearer '+token}
        async with TestClient(TestServer(m.application())) as client:
            assert (await client.get('/health')).status==200
            assert 'NobodyKnows' in await (await client.get('/')).text()
            assert (await client.post('/api/status')).status==401
            m.channel('add',12,'chat');m.count(12);m.count(55)
            a=await (await client.post('/api/status',headers=auth)).json()
            assert a['channels']==[dict(name='chat',count=1)] and a['devices'][0]['online']
            m.DB.execute("insert into notes values('garden','Test answer')")
            assert 'Test answer' in (await (await client.post('/api/ask',headers=auth,json={'q':'garden'})).json())['answer']
            assert (await client.post('/api/admin',headers=auth)).status==404
            await client.post('/api/leave',headers=auth)
            assert not m.snapshot()['devices'][0]['online']
            m.DB.execute('delete from devices')
            assert (await client.post('/api/status',headers=auth)).status==401
            m.DB.close();m.init();assert m.snapshot()['channels'][0]['count']==1
            b=m.make_bot(123,456)
            assert b.tree.get_command('nk',guild=m.discord.Object(id=123)).to_dict(b.tree)['name']=='nk'
            m.DB.close()
    print('All checks passed')
asyncio.run(test())
'''

if __name__ == '__main__' and sys.argv[1:] == ['install']:
    import subprocess, tempfile, os
    if not hasattr(os,'geteuid') or os.geteuid()!=0:
        sys.exit('Run as root on your Ubuntu VPS.')
    os.umask(0o022)
    with tempfile.TemporaryDirectory() as folder:
        for name, content in {'main.py':Path(__file__).read_text(encoding='utf8'),
                'index.html':HTML,'install.sh':INSTALL,'requirements.txt':REQUIREMENTS,
                'nkctl':CONTROL,'nobodyknows-fresh.service':UNIT,'test.py':TEST}.items():
            (Path(folder)/name).write_text(content,encoding='utf8')
        sys.exit(subprocess.run(['bash','install.sh'],cwd=folder).returncode)
"""NobodyKnows AI • isolated Ubuntu server and local operator console."""
import asyncio,datetime,hashlib,json,os,re,secrets,sqlite3,sys,time
from pathlib import Path
import aiohttp
from aiohttp import web
import discord
from discord import app_commands

ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get("NK_DATA","/var/lib/nobodyknows-fresh"))

DB=None
bot=None

def init():
    global DB
    DATA.mkdir(exist_ok=True,parents=True)
    DB=sqlite3.connect(DATA/'mainframe.db',isolation_level=None,timeout=8)
    DB.executescript("""
    pragma journal_mode=WAL;
    create table if not exists devices(name text primary key, digest text unique, last integer default 0);
    create table if not exists workers(digest text primary key);
    create trigger if not exists clean_worker after delete on devices begin delete from workers where digest=old.digest; end;
    create table if not exists channels(id text primary key,name text);
    create table if not exists counts(day text,id text,n integer,primary key(day,id));
    create table if not exists notes(title text primary key collate nocase,body text);
    create table if not exists events(id integer primary key,at integer,device text,state text);
    """)
def now():return int(time.time())
def day():return datetime.date.today().isoformat()
def digest(x):return hashlib.sha256(x.encode()).hexdigest()
def log(name,state):
    DB.execute("insert into events(at,device,state) values(?,?,?)",(now(),name,state))
def expire():
    for name, in DB.execute("select name from devices where last>0 and last<?",(now()-55,)).fetchall():
        DB.execute("update devices set last=0 where name=?",(name,));log(name,'offline')
def touch(name):
    expire()
    row=DB.execute("select last from devices where name=?",(name,)).fetchone()
    if not row:return
    if not row[0]:log(name,'online')
    if now()-row[0]>=5:DB.execute("update devices set last=? where name=?",(now(),name))
def registered(cid):
    return bool(DB.execute('select 1 from channels where id=?',(str(cid),)).fetchone())
def count(cid):
    if registered(cid):
        DB.execute('insert into counts values(?,?,1) on conflict(day,id) do update set n=n+1',(day(),str(cid)))
def channel(action,cid,name):
    if action=='add':
        DB.execute("insert or replace into channels values(?,?)",(str(cid),name))
        return 'Channel enabled.'
    DB.execute("delete from channels where id=?",(str(cid),))
    return 'Channel disabled.'
def snapshot():
    expire()
    return dict(day=day(),discord='connected' if bot and bot.is_ready() else ('connecting' if bot else 'off'),
        devices=[dict(name=n,online=bool(t)) for n,t in DB.execute("select name,last from devices order by name")],
        channels=[dict(name=n,count=v) for n,v in DB.execute("select name,coalesce(n,0) from channels left join counts on channels.id=counts.id and day=? order by name",(day(),))],
        events=list(DB.execute('select at,device,state from events order by id desc limit 12')))
jobs={}
async def ask(q):
    direct=DB.execute("select title,body from notes where title=?",(q,)).fetchone()
    if direct:return 'Owner note · '+direct[0]+'\n'+direct[1]
    if len(jobs)>=12:return 'Queue full. Try again shortly.'
    uid=secrets.token_hex(16)
    f=asyncio.get_running_loop().create_future()
    jobs[uid]=dict(q=q,result=f,owner=None)
    try:
        return await asyncio.wait_for(f,85)
    except asyncio.TimeoutError:
        return 'No processing client answered in 85 seconds. Start an approved client and retry.'
    finally:jobs.pop(uid,None)

async def work(req,op,name,identity):
    if not DB.execute('select 1 from workers where digest=?',(identity,)).fetchone():raise web.HTTPForbidden()
    touch(name)
    if op=='poll':
        for uid,j in jobs.items():
            if j['owner'] is None and not j['result'].done():
                j['owner']=identity
                return {'job':uid,'q':j['q']}
        return {}
    try:
        body=await req.json()
        uid=body['job'];answer=body['answer'].strip()
        if not isinstance(uid,str) or not 1<=len(answer)<=1800:raise ValueError()
    except (KeyError,TypeError,AttributeError,ValueError):raise web.HTTPBadRequest()
    j=jobs.get(uid)
    if not j or j['owner']!=identity or j['result'].done():raise web.HTTPConflict()
    j['result'].set_result('AI draft · '+name+'\n'+answer)
    return {'ok':True}

def make_bot(guild_id,owner):
    guild=discord.Object(id=guild_id)
    class Bot(discord.Client):
        async def setup_hook(self):
            # Upsert just this command. Never bulk-replace a guild's command list.
            cmd=self.tree.get_command('nk',guild=guild)
            async with aiohttp.ClientSession(headers={'Authorization':'Bot '+os.environ['NK_TOKEN']}) as s:
                async with s.post(f'https://discord.com/api/v10/applications/{self.application_id}/guilds/{guild_id}/commands',json=cmd.to_dict(self.tree)) as r:
                    r.raise_for_status()
        async def on_message(self,m):
            if m.guild and m.guild.id==guild_id and m.author.id!=self.user.id:count(m.channel.id)
    intents=discord.Intents.none();intents.guilds=True;intents.guild_messages=True
    b=Bot(intents=intents,allowed_mentions=discord.AllowedMentions.none())
    b.tree=app_commands.CommandTree(b)
    @b.tree.command(name='nk',description='NobodyKnows AI channel controls and questions',guild=guild)
    @app_commands.describe(question='Visible to an approved processing computer. Do not include private data.')
    @app_commands.choices(action=[app_commands.Choice(name=x,value=x) for x in ('add','remove','status','ask')])
    async def nk(i:discord.Interaction,action:str,question:str=''):
        if i.guild_id!=guild_id or not isinstance(i.channel,discord.TextChannel):return await i.response.send_message('Use a server text channel.',ephemeral=True)
        if action in ('add','remove'):
            answer=channel(action,i.channel_id,i.channel.name) if i.user.id==owner else 'Only the configured owner can change channels.'
        elif not registered(i.channel_id):answer='This channel is disabled.'
        elif action=='status':answer='Enabled · '+str(DB.execute('select coalesce(sum(n),0) from counts where day=? and id=?',(day(),str(i.channel_id))).fetchone()[0])+' messages today.'
        elif action=='ask' and 0<len(question.strip())<=500:
            await i.response.defer(ephemeral=True)
            return await i.followup.send(await ask(question.strip()),ephemeral=True)
        else:answer='Enter a question of up to 500 characters.'
        await i.response.send_message(answer,ephemeral=True)
    return b

async def index(req):
    return web.Response(text=HTML,content_type='text/html',headers={'X-Frame-Options':'DENY','Referrer-Policy':'no-referrer'})
async def health(req):return web.json_response({'service':'NobodyKnows AI','ready':True})
async def api(req):
    key=req.headers.get('Authorization','')
    if not key.startswith('Bearer '):raise web.HTTPUnauthorized()
    row=DB.execute('select name from devices where digest=?',(digest(key[7:]),)).fetchone()
    if not row:raise web.HTTPUnauthorized()
    name=row[0];op=req.match_info['op']
    if op in ('poll','answer'):out=await work(req,op,name,digest(key[7:]))
    elif op=='leave':
        if DB.execute('update devices set last=0 where name=? and last>0',(name,)).rowcount:log(name,'offline')
        out={}
    elif op=='status':
        touch(name);out=dict(snapshot(),you=name)
    elif op=='ask':
        try:q=(await req.json())['q'].strip()
        except (KeyError,ValueError,AttributeError,TypeError):raise web.HTTPBadRequest()
        if not 0<len(q)<=500:raise web.HTTPBadRequest()
        touch(name);out={'answer':await ask(q)}
        if not DB.execute('select 1 from devices where digest=?',(digest(key[7:]),)).fetchone():raise web.HTTPUnauthorized()
    else:raise web.HTTPNotFound()
    return web.json_response(out,headers={'Cache-Control':'no-store'})
async def background(app):
    global bot
    async def sweep():
        while True:expire();await asyncio.sleep(10)
    async def discord_loop():
        global bot
        while True:
            try:
                bot=make_bot(int(os.environ['NK_GUILD']),int(os.environ['NK_OWNER']))
                async with bot:await bot.start(os.environ['NK_TOKEN'])
            except Exception as ex:print('Discord unavailable:',type(ex).__name__,flush=True)
            await asyncio.sleep(60)
    tasks=[asyncio.create_task(sweep())]
    if os.getenv('NK_TOKEN'):tasks.append(asyncio.create_task(discord_loop()))
    yield
    for t in tasks:t.cancel()
    await asyncio.gather(*tasks,return_exceptions=True)
def application():
    app=web.Application(client_max_size=4096)
    app.router.add_get('/',index);app.router.add_get('/health',health);app.router.add_post('/api/{op}',api)
    app.cleanup_ctx.append(background)
    return app
if __name__=='__main__':
    init()
    cmd,*args=sys.argv[1:] or ['serve']
    if cmd=='serve':web.run_app(application(),host='127.0.0.1',port=8790,access_log=None)
    elif cmd in ('invite','worker') and len(args)==1 and re.fullmatch(r'[\w .-]{1,48}',args[0]) and args[0].strip():
        token=secrets.token_urlsafe(32)
        try:DB.execute('insert into devices(name,digest) values(?,?)',(args[0],digest(token)))
        except sqlite3.IntegrityError:sys.exit('Name in use. Revoke it first or choose another.')
        if cmd=='worker':DB.execute('insert into workers values(?)',(digest(token),))
        print('Give only this key to '+args[0]+' privately. It will not be shown again.\n'+token)
    elif cmd=='revoke' and len(args)==1:
        if DB.execute('delete from devices where name=?',args).rowcount:log(args[0],'revoked');print('Revoked')
        else:sys.exit('No matching device')
    elif cmd=='note' and len(args)==2 and 0<len(args[0])<=100 and 0<len(args[1])<=2000:
        DB.execute('insert or replace into notes values(?,?)',args);print('Saved for all authorized participants')
    elif cmd=='status':print(json.dumps(snapshot(),indent=2))
    else:sys.exit('Commands: invite NAME | revoke NAME | note TITLE TEXT | status')
