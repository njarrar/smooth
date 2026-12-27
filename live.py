
import ctypes, os, subprocess, time, traceback
from ctypes import wintypes as W
os.makedirs('live/home', exist_ok=True)
log = open('live/log.txt', 'w', encoding='utf-8')
def say(*a):
    print(*a, file=log, flush=True); print(*a, flush=True)
subprocess.run(['powershell', '-c', 'Set-DisplayResolution -Width 1920 -Height 1080 -Force'])
u = ctypes.windll.user32
u.SetProcessDPIAware()
say('screen', u.GetSystemMetrics(0), u.GetSystemMetrics(1))
open('live/home/config.toml', 'w', encoding='utf-8').write('[general]\nlanguage = "ar"\nwelcomed = true\nname = "ليلى"\n')
env = dict(os.environ, SMOOTH_HOME=os.path.abspath('live/home'))
p = subprocess.Popen([r'target\fast\smooth.exe'], env=env, stderr=open('live/err.txt', 'w'))
time.sleep(10)
import uiautomation as A
from PIL import ImageGrab
n = 0
def shot(name):
    global n
    time.sleep(1.2)
    n += 1
    ImageGrab.grab().save(f'live/{n:02}-{name}.png')
def parts():
    out = []
    def go(c, d):
        for k in c.GetChildren():
            r = k.BoundingRectangle
            out.append((k.Name, k.ControlTypeName, (r.left, r.top, r.right, r.bottom)))
            if d < 6: go(k, d + 1)
    for w in A.GetRootControl().GetChildren():
        if w.ProcessId == p.pid:
            r = w.BoundingRectangle
            out.append(('WINDOW ' + w.Name, w.ClassName, (r.left, r.top, r.right, r.bottom)))
            go(w, 0)
    return out
def dump(t):
    say('==', t)
    for x in parts(): say(*x)
def mouse(x, y, up=True, button=2):
    u.SetCursorPos(int(x), int(y)); time.sleep(.3)
    u.mouse_event(button, 0, 0, 0, 0); time.sleep(.05)
    if up: u.mouse_event(button * 2, 0, 0, 0, 0)
    time.sleep(.6)
def find(s, exact=False):
    for name, _, r in parts():
        if (s == name if exact else s in name) and not name.startswith('WINDOW') and r[2] > r[0]: return r
    say('NOT FOUND', s)
def click(s, at=.5, button=2, exact=False):
    r = find(s, exact)
    if r: mouse(r[0] + (r[2] - r[0]) * at, (r[1] + r[3]) / 2, True, button)
    return r
class KI(ctypes.Structure):
    _fields_ = [('vk', W.WORD), ('scan', W.WORD), ('flags', W.DWORD), ('time', W.DWORD), ('extra', ctypes.c_size_t)]
class IN(ctypes.Structure):
    _fields_ = [('type', W.DWORD), ('ki', KI), ('pad', ctypes.c_ubyte * 8)]
def key(vk=0, ch=None):
    for f in (0, 2):
        i = IN(1, KI(vk, ord(ch) if ch else 0, f | (4 if ch else 0) | (1 if vk in (0x25, 0x27) else 0), 0, 0))
        u.SendInput(1, ctypes.byref(i), ctypes.sizeof(IN))
    time.sleep(.08)
def typed(s):
    for c in s: key(ch=c)
def step(f):
    try: f()
    except Exception: say(traceback.format_exc())
def bar():
    shot('bar'); dump('bar')
def search():
    key(0x5B); time.sleep(1); shot('start'); dump('start')
    typed('مؤقت ١٠'); shot('typed'); dump('typed')
    key(0x25); key(0x25); key(0x25); shot('three-left')
    key(0x27); shot('one-right'); typed('5'); shot('five-put-in')
    f = find('ابحث')
    say('field', f)
    if f: mouse(f[2] - 60, (f[1] + f[3]) / 2); shot('clicked-near-the-start'); typed('ب'); shot('letter-there')
    key(0x1B); key(0x1B)
def quick():
    key(0x5B); time.sleep(.5); key(0x1B); time.sleep(.5); key(0x1B)
    if not click('الإعدادات السريعة'): return
    shot('quick'); dump('quick')
    r = find('مستوى الصوت') or find('السطوع')
    if r:
        mouse(r[0] + (r[2] - r[0]) * .25, (r[1] + r[3]) / 2); shot('slider-clicked-at-a-quarter-from-the-left'); dump('slider')
    key(0x1B)
def settings():
    click('الرئيسية, '); shot('home'); click('التالي', exact=True); shot('week-later')
    click('الإعدادات', exact=True); shot('settings'); dump('settings')
    click('المظهر'); shot('look')
    u.mouse_event(0x800, 0, 0, -600 & 0xffffffff, 0); shot('look-scrolled'); dump('look')
    click('الشريط', exact=True); shot('bar-page')
    click('عام', exact=True); shot('general')
    f = find('بماذا نناديك')
    click('تلقائي') if not find('العربية') else click('العربية'); shot('language-menu')
    click('English', exact=True); shot('english'); dump('english')
    click('English'); click('العربية', exact=True); shot('arabic-again')
    key(0x1B); key(0x1B)
def island():
    r = find('الذاكرة, '); x = (r[0] + r[2]) / 2; y = (r[1] + r[3]) / 2
    mouse(x, y, up=False)
    for i in range(1, 31): u.SetCursorPos(int(x - i * 9), int(y)); time.sleep(.03)
    shot('island-held'); u.mouse_event(4, 0, 0, 0, 0); shot('memory-dragged-left'); dump('dragged')
def mixed(tag):
    key(0x5B); time.sleep(1)
    typed('مرحبا Smooth بك'); shot(tag + '-typed')
    key(0x24); key(0x27); shot(tag + '-home-then-right-stays')
    key(0x25); key(0x25); shot(tag + '-two-left')
    u.keybd_event(0x10, 0, 0, 0)
    for _ in range(7): key(0x25)
    u.keybd_event(0x10, 0, 2, 0)
    shot(tag + '-seven-selected')
    typed('_'); shot(tag + '-replaced'); say(tag, [x for x in parts() if x[1] == 'RadioButtonControl'])
    key(0x1B); time.sleep(.6)
    for name, s in (('arabic-and-space', 'مرحبا   '), ('latin-and-space', 'hello   '), ('long', 'مرحبا ' * 60 + 'Smooth')):
        typed(s); shot(tag + '-' + name); u.keybd_event(0x11, 0, 0, 0); key(0x41); u.keybd_event(0x11, 0, 2, 0); shot(tag + '-' + name + '-all'); key(0x2E); time.sleep(.4)
    key(0x1B); time.sleep(.5); key(0x1B)
def english():
    mixed('ar')
    click('الرئيسية, '); click('الإعدادات', exact=True); click('عام', exact=True); click('العربية'); click('English', exact=True)
    key(0x1B); time.sleep(.5); key(0x1B); time.sleep(.5)
    mixed('en')
def drag():
    r = find('File Explorer'); x = (r[0] + r[2]) / 2; y = (r[1] + r[3]) / 2
    mouse(x, y, up=False)
    for i in range(1, 21): u.SetCursorPos(int(x - i * 3), int(y)); time.sleep(.03)
    shot('app-held'); u.mouse_event(4, 0, 0, 0, 0); shot('explorer-dragged-left'); dump('app-dragged')
def menu():
    r = click('Explorer', .5, 8) or click('File', .5, 8)
    shot('menu'); dump('menu'); key(0x1B)
for f in (bar, search, quick, settings, menu, drag, island, english): step(f)
say('alive', p.poll())
subprocess.run([r'target\fast\smooth.exe', '--quit'], env=env)
