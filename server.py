import ai,json,os,secrets,threading,webbrowser,urllib.request,datetime
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PORT=8765; LOCK=threading.Lock(); SESS={}
ROLES=["admin","student","teacher","principal","officer"]
def seed():
    u=lambda n,p,r,w:{"username":n,"password":p,"role":r,"recovery":w}
    return {"users":[u("admin","1234","admin","shakthi"),u("student1","Stu@123","student","mango"),u("teacher1","Teach@123","teacher","lotus"),u("principal1","Head@123","principal","banyan"),u("officer1","Beo@123","officer","river")],"ifa":[],"symptoms":[],"hb":[],"alerts":[],"dist":[]}
def save():
    os.makedirs("data",exist_ok=True)
    with open("data/db.tmp","w",encoding="utf-8") as f: json.dump(DB,f,indent=1)
    os.replace("data/db.tmp","data/db.json")
    t=["SHAKTHI AI - LOGIN DETAILS (updates automatically)","KEEP PRIVATE: passwords are in plain text. Do not share this folder with students.","",
    "START: install Python 3 once (tick Add to PATH), then double-click Start_SHAKTHI_AI.bat","Opens http://127.0.0.1:8765","",
    "Admin login: choose role admin, type ANY name, use the admin password.","","ROLE | USERNAME | PASSWORD | RECOVERY WORD"]
    t+=[" | ".join([x["role"],x["username"],x["password"],x["recovery"]]) for x in DB["users"]]
    t+=["","FORGOT PASSWORD: on the login screen, enter username, recovery word and a new password.",
    "AI AND VOICE: install Ollama, then run Setup_AI.bat once with internet.",
    "GOVT LOGO: with written permission, save it as assets/karnataka_govt_logo.png"]
    with open("README.txt","w",encoding="utf-8",newline="\r\n") as f: f.write("\n".join(t))
DB=json.load(open("data/db.json",encoding="utf-8")) if os.path.exists("data/db.json") else seed()
DB.setdefault("hb",[])
save()
KB={"anemia anaemia iron ifa ರಕ್ತಹೀನತೆ":"Anemia means low haemoglobin. Take the weekly IFA tablet after food, eat greens, ragi, jaggery and pulses with lemon or amla. Ask the ANM/PHC for an Hb test.\nರಕ್ತಹೀನತೆ ತಡೆಯಲು ವಾರಕ್ಕೊಮ್ಮೆ IFA ಮಾತ್ರೆ ತೆಗೆದುಕೊಳ್ಳಿ ಮತ್ತು Hb ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.",
"period menstrual ಮುಟ್ಟು":"Periods are normal. Change pads every 4-6 hours and wash hands. See a doctor for severe pain or very heavy bleeding.\nಮುಟ್ಟು ಸಹಜ. 4-6 ಗಂಟೆಗೊಮ್ಮೆ ಪ್ಯಾಡ್ ಬದಲಿಸಿ.",
"safe help touch ಸಹಾಯ":"Call 112 (emergency), 181 (women) or 1098 (children), and tell a trusted adult.\nತುರ್ತು ಸಹಾಯಕ್ಕೆ 112, 181 ಅಥವಾ 1098 ಗೆ ಕರೆ ಮಾಡಿ."}
def ask(q):
    for k,v in KB.items():
        if any(w in q.lower() for w in k.split()): return v
    try:
        b=json.dumps({"model":"gemma2:2b","stream":False,"options":{"num_ctx":2048},"prompt":"You tutor school children in Karnataka. Be brief and safe. Reply in the question's language. For health issues say to see the school ANM.\nQuestion: "+q}).encode()
        r=urllib.request.urlopen("http://127.0.0.1:11434/api/generate",b,timeout=120)
        return json.load(r)["response"]+"\n(AI answer - check with your teacher)"
    except Exception: return "I only have built-in answers on anemia, periods and safety. Ask your admin to set up the AI tutor."
def find(n): return next((x for x in DB["users"] if x["username"].lower()==n.lower()),None)
def view(s):
    r,n=s["role"],s["name"]
    if r=="admin": return {"users":DB["users"]}
    if r=="student": return {k:[x for x in DB[k] if x["by"]==n] for k in("ifa","symptoms","hb")}
    if r=="teacher": return {"dist":DB["dist"]}
    v={"Students":sum(x["role"]=="student" for x in DB["users"]),"IFA check-ins":len(DB["ifa"]),"Students reporting symptoms":len({x["by"] for x in DB["symptoms"]}),"Class distribution entries":len(DB["dist"])}
    return {"summary":v,**({"alerts":DB["alerts"]} if r=="principal" else {})}
def act(p,d):
    g=lambda k:str(d.get(k,"")).strip()[:500]
    if p=="login":
        n,pw,r=g("username"),g("password"),g("role")
        if r=="admin": u=next((x for x in DB["users"] if x["role"]=="admin" and x["password"]==pw),None) if n else None
        else:
            u=find(n); u=u if u and u["role"]==r and u["password"]==pw else None
        if not u: return {"error":"Wrong username, password or role."}
        t=secrets.token_hex(16); SESS[t]={"role":u["role"],"name":u["username"]}
        return {"token":t,"role":u["role"],"name":n}
    if p=="forgot":
        u=find(g("username"))
        if not u or u["recovery"]!=g("recovery") or len(g("password"))<4: return {"error":"Check username and recovery word. Password needs 4+ characters."}
        u["password"]=g("password"); save(); return {"ok":"Password changed. README.txt is updated."}
    s=SESS.get(g("token"))
    if not s: return {"error":"Please log in again."}
    r,now=s["role"],datetime.datetime.now().strftime("%d-%m-%Y %H:%M")
    if p=="data": return view(s)
    if p=="ask": return {"answer":ask(g("q"))}
    if p=="chat": return {"answer":ai.chat(d["messages"],bool(d.get("kn")))}
    if p=="stt": return ai.stt(d["audio"],bool(d.get("kn")))
    if p in("ifa","symptoms","alerts","hb") and r=="student": DB[p].append({"by":s["name"],"at":now,"text":g("text")})
    elif p=="dist" and r=="teacher": DB["dist"].append({"at":now,"text":g("text")})
    elif p=="user" and r=="admin":
        old=find(g("old")); n,pw,w,ro=g("username"),g("password"),g("recovery"),g("role")
        if not n or len(pw)<4 or not w or ro not in ROLES: return {"error":"Fill all fields. Password needs 4+ characters."}
        if find(n) not in(None,old): return {"error":"That username is taken."}
        if old and old["role"]=="admin" and ro!="admin": return {"error":"Admin role cannot be changed."}
        if old:
            for k in("ifa","symptoms","alerts","hb"):
                for x in DB[k]:
                    if x["by"]==old["username"]: x["by"]=n
        else: old={}; DB["users"].append(old)
        old.update(username=n,password=pw,recovery=w,role=ro)
        for t,v in list(SESS.items()):
            if v is not s: del SESS[t]
    else: return {"error":"Not allowed."}
    save(); return {"ok":"Saved."}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def out(self,b,t,c=200):
        self.send_response(c); self.send_header("Content-Type",t); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        files={"/student.js":("student.js","text/javascript; charset=utf-8"),"/":("index.html","text/html; charset=utf-8"),"/assets/nammaweb_logo.png":("assets/nammaweb_logo.png","image/png"),"/assets/anemia.svg":("assets/anemia.svg","image/svg+xml"),"/assets/karnataka_govt_logo.png":("assets/karnataka_govt_logo.png","image/png")}
        f=files.get(self.path)
        if f and os.path.exists(f[0]): self.out(open(f[0],"rb").read(),f[1])
        else: self.out(b"","text/plain",404)
    def do_POST(self):
        if self.headers.get("Host")!=f"127.0.0.1:{PORT}" or self.headers.get("Content-Type")!="application/json": return self.out(b"","text/plain",403)
        try:
            d=json.loads(self.rfile.read(min(int(self.headers["Content-Length"]),4000000)))
            p=self.path[1:]
            if p in("ask","chat","stt") and d.get("token") in SESS: res=act(p,d)
            else:
                with LOCK: res=act(p,d)
        except Exception: res={"error":"Request failed."}
        self.out(json.dumps(res).encode(),"application/json")
srv=ThreadingHTTPServer(("127.0.0.1",PORT),H)
print("SHAKTHI AI running. Keep this window open. Close it to stop.")
webbrowser.open(f"http://127.0.0.1:{PORT}"); srv.serve_forever()
