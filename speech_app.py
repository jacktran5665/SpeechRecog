import tkinter as tk
import vosk, pyaudio, json, threading, sys, time, re

# --- Setup speech ---
try:
    model = vosk.Model("vosk-model-en-us-0.22")
    pa = pyaudio.PyAudio()
    stream = pa.open(format=pyaudio.paInt16, channels=1, rate=16000,
                     input=True, frames_per_buffer=4096)
    stream.start_stream()
except Exception as e:
    print("Init error:", e); sys.exit(1)

# --- UI ---
root = tk.Tk()
root.overrideredirect(True)
root.wm_attributes("-topmost", True, "-transparentcolor", "black")
root.configure(bg="black")
root.geometry(f"1200x120+{root.winfo_screenwidth()//2-600}+{root.winfo_screenheight()-200}")
label = tk.Label(root, bg="black", fg="white",
                 font=("Segoe UI", 32, "bold"), wraplength=1150)
label.pack(expand=True, fill="both")

# --- State ---
buffer, current = [], ""
last_talk = last_final = time.time()
TIMEOUT, MIN_CONF = 3, 0.7
FILLERS = {'um','uh','ah','er','the'}
CORRECTIONS = {"youre":"you're","theyre":"they're","cant":"can't","wont":"won't",
               "dont":"don't","isnt":"isn't","arent":"aren't","wasnt":"wasn't","werent":"weren't","im":"I'm"}

def clean(txt):
    if not txt: return ""
    words = [re.sub(r'\W','',w) for w in txt.lower().split()]
    fixed = []
    for w in words:
        if (len(w)>1 or w=="i") and w not in FILLERS:
            w = CORRECTIONS.get(w, w)
            if w == "i": w = "I"
            fixed.append(w)
    return " ".join(fixed).capitalize() if fixed else ""

def show(txt, end=False):
    global buffer, current, last_talk, last_final
    if end:
        buffer, current = [], ""
        last_final = time.time()
    else:
        current = txt
    last_talk = time.time()
    label.config(text=txt)

def listen():
    rec = vosk.KaldiRecognizer(model,16000)
    print("Ready!")
    while True:
        try:
            data = stream.read(2048, exception_on_overflow=False)
            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                txt = clean(res.get("text",""))
                if txt and res.get("confidence",0)>=MIN_CONF:
                    buffer.extend(txt.split())
                    sentence = " ".join(buffer)
                    if len(buffer)>=15: root.after_idle(lambda: show(sentence,1))
                    else: root.after_idle(lambda: show(sentence+"..."))
            else:
                partial = clean(json.loads(rec.PartialResult()).get("partial",""))
                if partial: root.after_idle(lambda: show(" ".join(buffer+[partial])+"..."))
        except: time.sleep(0.1)

def silence():
    global buffer
    if buffer and time.time()-last_final>TIMEOUT:
        root.after_idle(lambda: show(" ".join(buffer),1))
    if time.time()-last_talk>2:
        label.config(text="...")
    root.after(500,silence)

def close(*_):
    stream.stop_stream(), stream.close(), pa.terminate(), root.destroy()

root.protocol("WM_DELETE_WINDOW", close)
root.bind("<Button-3>", close)
threading.Thread(target=listen, daemon=True).start()
silence()
root.mainloop()
