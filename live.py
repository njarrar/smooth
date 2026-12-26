import ctypes, json, os, subprocess, time
from ctypes import wintypes as W
from PIL import ImageGrab
import uiautomation as A
os.makedirs('live/home', exist_ok=True)
subprocess.run(['powershell', '-c', 'Set-DisplayResolution -Width 1920 -Height 1080 -Force'])
u = ctypes.windll.user32
u.SetProcessDPIAware()
open('live/home/config.toml', 'w').write('[general]\nlanguage = "en"\nwelcomed = true\n')
home = os.path.abspath('live/home')
env = dict(os.environ, SMOOTH_HOME=home)
exe = r'target\fast\smooth.exe'
bad = []
def check(what, ok):
    print('ok  ' if ok else 'BAD ', what, flush=True)
    if not ok: bad.append(what)
class KI(ctypes.Structure):
    _fields_ = [('vk', W.WORD), ('scan', W.WORD), ('flags', W.DWORD), ('time', W.DWORD), ('extra', ctypes.c_size_t)]
class IN(ctypes.Structure):
    _fields_ = [('type', W.DWORD), ('ki', KI), ('pad', ctypes.c_ubyte * 8)]
def key(vk=0, ch=None):
    for f in (0, 2):
        i = IN(1, KI(vk, ord(ch) if ch else 0, f | (4 if ch else 0), 0, 0))
        u.SendInput(1, ctypes.byref(i), ctypes.sizeof(IN))
    time.sleep(.08)
def shot(name):
    time.sleep(1.2); ImageGrab.grab().save(f'live/{name}.png')
def cpu(pid, secs):
    q = f'(Get-Process -Id {pid}).TotalProcessorTime.TotalMilliseconds'
    get = lambda: float(subprocess.run(['powershell', '-c', q], capture_output=True, text=True).stdout)
    a = get(); time.sleep(secs); return (get() - a) / secs
def search(text, name):
    key(0x5B); time.sleep(1)
    for c in text: key(ch=c)
    shot(name)
def names():
    out = []
    def go(c, d):
        for k in c.GetChildren():
            out.append(k.Name)
            if d < 6: go(k, d + 1)
    for w in A.GetRootControl().GetChildren():
        if w.ProcessId == p.pid: go(w, 0)
    return out
def shows(what, text):
    n = names()
    ok = any(text in x for x in n)
    check(what, ok)
    if not ok: print(n, flush=True)
def load(name):
    p = os.path.join(home, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
p = subprocess.Popen([exe], env=env, stderr=open('live/err.txt', 'w'))
time.sleep(10)
shot('1-bar')
search('100+10%', '2-percent'); shows('100+10% is 110', '110'); key(0x1B); key(0x1B)
search('timer 1:00:30', '3-timer'); shows('timer of an hour and 30 seconds', '1h 30s'); key(0x0D); time.sleep(1); shot('4-timer-runs')
shows('the bar is all there', 'Search')
subprocess.run(['powershell', '-c', 'Set-Clipboard "Kept across a restart"']); time.sleep(4)
s = load('stash.json')
check('the clipboard list was written while running', s is not None and 'Kept across' in json.dumps(s))
print('idle ms of cpu per second', cpu(p.pid, 20), flush=True)
t = subprocess.Popen(['powershell', '-c', '$n=0; while($n -lt 1500){$host.UI.RawUI.WindowTitle="Count $n"; $n++; Start-Sleep -Milliseconds 20}'], creationflags=subprocess.CREATE_NEW_CONSOLE)
time.sleep(4)
print('ms of cpu per second while a title counts', cpu(p.pid, 20), flush=True)
shot('5-title'); t.kill()
check('still running', p.poll() is None)
subprocess.run(['powershell', '-c', 'Set-Clipboard "Copied just before the end"']); time.sleep(.6)
subprocess.run([exe, '--quit'], env=env); time.sleep(2)
check('ended', p.poll() is not None)
check('what was copied last is on the disk', 'just before the end' in json.dumps(load('stash.json')))
check('no crash', not os.path.exists(os.path.join(home, 'crash.txt')))
print(sorted(os.listdir(home)), open('live/err.txt').read())
raise SystemExit(1 if bad else 0)
