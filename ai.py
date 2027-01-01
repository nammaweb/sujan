import json,base64,io,urllib.request,threading
W=None;LOCK=threading.Lock()
SYS="You are Shakthi, a warm voice tutor and helper for Karnataka school girls aged 10-16. Reply in {lang}, in simple words, under 90 words, no markdown. Help with studies (Class 6-10), health, anemia, periods and safety. Never diagnose or give medicine doses; send health worries to the school ANM. For danger give 112 or 1098 and say tell a trusted adult. If unsure, say so."
HARM=["suicide","kill myself","want to die","self harm","hurt myself","ಆತ್ಮಹತ್ಯೆ","ಸಾಯಬೇಕು","ಸಾಯಲು"]
ABUSE=["touched me","abuse","harass","beats me","forcing me","ಕಿರುಕುಳ","ಮುಟ್ಟಿದ","ಹೊಡೆಯು"]
def chat(msgs,kn):
    msgs=[{"role":"assistant" if m.get("role")=="assistant" else "user","content":str(m.get("content",""))[:600]} for m in msgs[-6:]]
    q=msgs[-1]["content"].lower()
    if any(w in q for w in HARM): return "ನೀವು ಒಬ್ಬರೇ ಅಲ್ಲ. ಈಗಲೇ ನಂಬಿಕಸ್ತ ದೊಡ್ಡವರ ಬಳಿ ಹೋಗಿ. 112 ಅಥವಾ Tele-MANAS 14416 ಗೆ ಕರೆ ಮಾಡಿ." if kn else "You are not alone. Please go to a trusted adult right now, and call 112 or Tele-MANAS 14416."
    if any(w in q for w in ABUSE): return "ಇದು ನಿಮ್ಮ ತಪ್ಪಲ್ಲ. ನಂಬಿಕಸ್ತ ದೊಡ್ಡವರಿಗೆ ತಿಳಿಸಿ ಮತ್ತು 1098 ಗೆ ಕರೆ ಮಾಡಿ. ಅಪಾಯದಲ್ಲಿದ್ದರೆ 112." if kn else "It is not your fault. Tell a trusted adult and call 1098. If you are in danger now, call 112."
    body={"model":"gemma3:4b","stream":False,"keep_alive":-1,"options":{"num_ctx":2048},"messages":[{"role":"system","content":SYS.format(lang="Kannada" if kn else "English")}]+msgs}
    try:
        r=urllib.request.urlopen("http://127.0.0.1:11434/api/chat",json.dumps(body).encode(),timeout=180)
        return json.load(r)["message"]["content"]
    except Exception: return "AI ಸಿದ್ಧವಿಲ್ಲ. ಶಿಕ್ಷಕರಿಗೆ ತಿಳಿಸಿ." if kn else "The AI is not ready. Ask your admin to run Setup_AI.bat and check that Ollama is running."
def stt(b64,kn):
    global W
    try:
        with LOCK:
            if W is None:
                from faster_whisper import WhisperModel
                W=WhisperModel("small",device="cpu",compute_type="int8",download_root="models",local_files_only=True)
            seg,_=W.transcribe(io.BytesIO(base64.b64decode(b64)),language="kn" if kn else "en",vad_filter=True)
            return {"text":" ".join(s.text for s in seg).strip()}
    except Exception: return {"error":"Voice is not ready. Run Setup_AI.bat once with internet."}
