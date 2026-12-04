#!/usr/bin/env python3
"""
wv2.py — веб-сторінка у ВЛАСНОМУ вікні програми (Microsoft WebView2), як у звичайних
програм з інтерфейсом на HTML/CSS (OneDrive, Teams, Roblox тощо).

Вікно створює сама програма: WS_POPUP без рамки й заголовка, без кнопки на панелі задач,
з прозорим фоном — тож видно рівно те, що намалювала сторінка (картку з заокругленими
кутами). Ні рамки, ні смужки з ✕, ні окремого браузера, який можна закрити чи «втратити».

Потрібні: WebView2Loader.dll поруч (офіційний, від Microsoft, ~190 КБ) і WebView2 Runtime
(є в Windows 11 і в Windows 10 разом з Edge). Без них Host.state == "failed" —
програма показує звичайне Tk-вікно. Тільки стандартна бібліотека (ctypes, COM вручну).
"""
import collections
import ctypes
import os
import threading
import time
from ctypes import wintypes as W

import dc_core

DLL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "WebView2Loader.dll")

# власні копії бібліотек: інші модулі задають argtypes на спільному ctypes.windll.user32
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
HR = ctypes.c_long
LRESULT = ctypes.c_ssize_t

WS_POPUP, WS_CLIPCHILDREN = 0x80000000, 0x02000000
WS_EX_TOOLWINDOW, WS_EX_TOPMOST, WS_EX_NOREDIRECTIONBITMAP = 0x80, 0x08, 0x00200000
WM_DESTROY, WM_MOVE, WM_SIZE, WM_SETFOCUS, WM_CLOSE, WM_ERASEBKGND = 0x02, 0x03, 0x05, 0x07, 0x10, 0x14
WM_RUN = 0x8001                                   # WM_APP + 1: виконати команди з черги
HWND_TOPMOST = -1
SWP_NOACTIVATE, SWP_SHOWWINDOW = 0x10, 0x40

# Сторінка має бути повністю готова (намальована, зі шрифтами) ще до показу вікна. Інакше
# рушій вважає сховане вікно «закритим іншими вікнами», не малює її, і після показу картка
# з'являлась із запізненням і без тексту (перевірено на екрані). Тому вимикаємо пригальмовування
# схованих сторінок і обчислення «закритості» вікна (CalculateNativeWinOcclusion).
BROWSER_ARGS = ("--disable-background-timer-throttling --disable-renderer-backgrounding "
                "--disable-backgrounding-occluded-windows --force-dark-mode "
                "--disable-features=Translate,msSmartScreenProtection,CalculateNativeWinOcclusion")

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
user32.DefWindowProcW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
user32.DefWindowProcW.restype = LRESULT
kernel32.GetModuleHandleW.restype = W.HMODULE
kernel32.GetModuleHandleW.argtypes = [W.LPCWSTR]
kernel32.SetEnvironmentVariableW.argtypes = [W.LPCWSTR, W.LPCWSTR]
user32.SetWindowPos.argtypes = [W.HWND, W.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, W.UINT]
user32.ShowWindow.argtypes = [W.HWND, ctypes.c_int]
user32.IsWindow.argtypes = [W.HWND]
user32.IsWindowVisible.argtypes = [W.HWND]
user32.DestroyWindow.argtypes = [W.HWND]
user32.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
user32.GetClientRect.argtypes = [W.HWND, ctypes.POINTER(W.RECT)]
user32.RegisterClassW.argtypes = [ctypes.c_void_p]
user32.GetMessageW.argtypes = [ctypes.POINTER(W.MSG), W.HWND, W.UINT, W.UINT]
user32.TranslateMessage.argtypes = [ctypes.POINTER(W.MSG)]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(W.MSG)]
user32.DispatchMessageW.restype = LRESULT
user32.CreateWindowExW.restype = W.HWND
user32.CreateWindowExW.argtypes = [W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, ctypes.c_int, ctypes.c_int,
                                   ctypes.c_int, ctypes.c_int, W.HWND, W.HMENU, W.HINSTANCE, W.LPVOID]


class _WNDCLASS(ctypes.Structure):
    _fields_ = [("style", W.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int), ("hInstance", W.HINSTANCE), ("hIcon", W.HICON),
                ("hCursor", W.HANDLE), ("hbrBackground", W.HBRUSH), ("lpszMenuName", W.LPCWSTR),
                ("lpszClassName", W.LPCWSTR)]


class _COLOR(ctypes.Structure):
    _fields_ = [("A", ctypes.c_ubyte), ("R", ctypes.c_ubyte), ("G", ctypes.c_ubyte), ("B", ctypes.c_ubyte)]


_GUID = ctypes.c_byte * 16


def _iid(s):
    """GUID-рядок -> 16 байт у порядку Windows (без модуля uuid: його може не бути в exe)."""
    b = bytes.fromhex(s.replace("-", ""))
    return b[3::-1] + b[5:3:-1] + b[7:5:-1] + b[8:]


IID_UNKNOWN = _iid("00000000-0000-0000-C000-000000000046")
IID_AGILE = _iid("94ea2b94-e9cc-49e0-c0ff-ee64ca8f5b90")
IID_CONTROLLER2 = "c979903e-d4ca-4228-92eb-47ee3fa96eab"
IID_SETTINGS3 = "fdb5ab74-af33-4854-84f0-0a631deb5eba"
HANDLER_IIDS = {_iid(s) for s in (
    "4e8a3389-c9d8-4bd2-b6b5-124fee6cc14d",     # CreateCoreWebView2EnvironmentCompletedHandler
    "6c4819f3-c9b7-4260-8127-c9f5bde7f68c",     # CreateCoreWebView2ControllerCompletedHandler
    "d33a35bf-1c49-4f98-93ab-006e0533fe1c",     # NavigationCompletedEventHandler
    "79e0aea4-990b-42d9-aa1d-0fcc2e5bc7f1",     # ProcessFailedEventHandler
)} | {IID_UNKNOWN, IID_AGILE}

_QI = ctypes.WINFUNCTYPE(HR, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
_REF = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
_EnvDone = ctypes.WINFUNCTYPE(HR, ctypes.c_void_p, HR, ctypes.c_void_p)
_CtlDone = ctypes.WINFUNCTYPE(HR, ctypes.c_void_p, HR, ctypes.c_void_p)
_Event = ctypes.WINFUNCTYPE(HR, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)


def _handler(proto, fn, keep):
    """Найпростіший COM-об'єкт: IUnknown + Invoke. Живе, поки живе Host (keep)."""
    def qi(this, riid, ppv):
        if bytes(ctypes.string_at(riid, 16)) in HANDLER_IIDS:
            ppv[0] = this
            return 0
        ppv[0] = None
        return 0x80004002 - (1 << 32)                # E_NOINTERFACE

    def invoke(*a):
        try:
            fn(*a[1:])
        except Exception as e:
            dc_core.dlog("wv2 callback fail " + repr(e))
        return 0
    fns = (_QI(qi), _REF(lambda this: 1), _REF(lambda this: 1), proto(invoke))
    vt = (ctypes.c_void_p * 4)(*[ctypes.cast(f, ctypes.c_void_p) for f in fns])
    obj = ctypes.c_void_p(ctypes.addressof(vt))
    keep.extend((fns, vt, obj))
    return ctypes.byref(obj)


def _vcall(ptr, idx, *argtypes):
    """Метод COM-інтерфейсу за номером у vtable (порядок — з WebView2.idl)."""
    vt = ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    return ctypes.WINFUNCTYPE(HR, ctypes.c_void_p, *argtypes)(vt[idx])


def _qi(ptr, iid):
    out = ctypes.c_void_p()
    g = _GUID.from_buffer_copy(_iid(iid))
    hr = _vcall(ptr, 0, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(ptr, ctypes.byref(g), ctypes.byref(out))
    return out if hr == 0 and out.value else None


_cls = {"done": False, "proc": None}
_hosts = {}
_lock = threading.Lock()


def available():
    return os.path.exists(DLL)


def _wndproc(hwnd, msg, wp, lp):
    h = _hosts.get(hwnd)
    if h is not None:
        r = h._on_msg(msg, wp, lp)
        if r is not None:
            return r
    return user32.DefWindowProcW(hwnd, msg, wp, lp)


def _register():
    with _lock:
        if _cls["done"]:
            return
        _cls["proc"] = WNDPROC(_wndproc)
        wc = _WNDCLASS(lpfnWndProc=_cls["proc"], lpszClassName="DACWebHost",
                       hInstance=kernel32.GetModuleHandleW(None))
        _cls["wc"] = wc
        user32.RegisterClassW(ctypes.byref(wc))
        _cls["done"] = True


class Host:
    """Одне вікно з веб-сторінкою. Усі методи можна викликати з будь-якого потоку:
    справжня робота йде у власному потоці вікна (так вимагає WebView2)."""

    def __init__(self, url, title, profile, size=(460, 452)):
        self.url, self.title, self.profile, self.size = url, title, profile, size
        self.hwnd = None
        self.state = "starting"            # starting -> ready | failed | closed
        self.user_closed = False           # Alt+F4 по вікну: ховаємо, а не руйнуємо
        self.on_screen = False             # False — «припарковане» за межами екрана, готове
        self.started = time.monotonic()
        self.ready_evt = threading.Event()
        self._ctl = self._wv = None
        self._keep = []
        self._cmds = collections.deque()
        threading.Thread(target=self._run, name="wv2-host", daemon=True).start()

    # ---------------------------------------------------------------- API --- #
    def alive(self):
        return self.state == "ready" and bool(self.hwnd) and bool(user32.IsWindow(self.hwnd))

    def place(self, x, y, w, h, show=True, activate=False):
        if not show:
            return self.hide()
        self.on_screen = True
        fl = SWP_SHOWWINDOW | (0 if activate else SWP_NOACTIVATE)
        self._post(lambda: user32.SetWindowPos(self.hwnd, W.HWND(HWND_TOPMOST), int(x), int(y), int(w), int(h), fl))

    def hide(self):
        self.on_screen = False
        self._post(self._park)

    def _park(self):
        """«Сховати» = відсунути далеко за межі екрана, але НЕ ховати вікно (SW_HIDE).
        Схованому вікну веб-рушій перестає малювати сторінку, і після Ctrl+V картка з'являлась
        із запізненням і без тексту. Припаркована сторінка вже намальована — показ миттєвий
        (перевірено на екрані: 0 мс). Анімацію місяця в цей час зупиняє сама сторінка (webui vis)."""
        if self.hwnd:
            user32.SetWindowPos(self.hwnd, None, -32000, -32000, 0, 0,
                                0x0001 | 0x0004 | SWP_NOACTIVATE | SWP_SHOWWINDOW)   # NOSIZE | NOZORDER

    def close(self):
        if self.state != "failed":
            self.state = "closed"
        self._post(self._destroy)

    # -------------------------------------------------------------- потік --- #
    def _post(self, fn):
        self._cmds.append(fn)
        if self.hwnd:
            user32.PostMessageW(self.hwnd, WM_RUN, 0, 0)

    def _fail(self, why):
        if self.state in ("starting", "ready"):
            dc_core.dlog("wv2: " + why)
        self.state = "failed"
        self.ready_evt.set()
        self._destroy()

    def _destroy(self):
        if self._ctl:
            try:
                _vcall(self._ctl, 24)(self._ctl)            # ICoreWebView2Controller::Close
            except Exception:
                pass
            self._ctl = self._wv = None
        if self.hwnd and user32.IsWindow(self.hwnd):
            user32.DestroyWindow(self.hwnd)

    def _run(self):
        try:
            ctypes.windll.ole32.CoInitializeEx(None, 2)     # STA — так вимагає WebView2
            _register()
            w, h = self.size
            hwnd = user32.CreateWindowExW(WS_EX_TOOLWINDOW | WS_EX_TOPMOST | WS_EX_NOREDIRECTIONBITMAP,
                                          "DACWebHost", self.title, WS_POPUP | WS_CLIPCHILDREN,
                                          -32000, -32000, w, h, None, None, kernel32.GetModuleHandleW(None), None)
            if not hwnd:
                self.state = "failed"
                self.ready_evt.set()
                dc_core.dlog("wv2: CreateWindow failed")
                return
            self.hwnd = hwnd
            _hosts[hwnd] = self
            try:
                v = ctypes.c_int(1)                          # без системних заокруглень і анімацій Windows
                for attr in (3, 33):                         # DWMWA_TRANSITIONS_FORCEDISABLED, CORNER = DONOTROUND
                    ctypes.windll.dwmapi.DwmSetWindowAttribute(W.HWND(hwnd), attr, ctypes.byref(v), 4)
            except Exception:
                pass
            self._park()                                     # готове, але поза екраном
            if self._cmds:
                user32.PostMessageW(hwnd, WM_RUN, 0, 0)
            self._create_env()
            msg = W.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
        except Exception as e:
            self.state = "failed"
            self.ready_evt.set()
            dc_core.dlog("wv2 thread fail " + repr(e))
        finally:
            _hosts.pop(self.hwnd, None)
            if self.state not in ("failed",):
                self.state = "closed"
            self.ready_evt.set()

    def _create_env(self):
        if not available():
            return self._fail("WebView2Loader.dll missing")
        try:
            dll = ctypes.WinDLL(DLL)
        except OSError as e:
            return self._fail("loader dll: " + repr(e))
        os.makedirs(self.profile, exist_ok=True)
        kernel32.SetEnvironmentVariableW("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", BROWSER_ARGS)
        create = dll.CreateCoreWebView2EnvironmentWithOptions
        create.restype = HR
        create.argtypes = [W.LPCWSTR, W.LPCWSTR, ctypes.c_void_p, ctypes.c_void_p]
        hr = create(None, self.profile, None, _handler(_EnvDone, self._on_env, self._keep))
        if hr != 0:
            self._fail("no WebView2 runtime (hr=0x%08X)" % (hr & 0xFFFFFFFF))

    def _on_env(self, hr, env):
        if hr != 0 or not env:
            return self._fail("environment hr=0x%08X" % (hr & 0xFFFFFFFF))
        _vcall(env, 3, W.HWND, ctypes.c_void_p)(env, self.hwnd, _handler(_CtlDone, self._on_ctl, self._keep))

    def _on_ctl(self, hr, ctl):
        if hr != 0 or not ctl:
            return self._fail("controller hr=0x%08X" % (hr & 0xFFFFFFFF))
        ctl = ctypes.c_void_p(ctl)
        _vcall(ctl, 1)(ctl)                                  # AddRef: контролер наш, поки вікно живе
        self._ctl = ctl
        c2 = _qi(ctl, IID_CONTROLLER2)
        if c2:
            _vcall(c2, 27, _COLOR)(c2, _COLOR(0, 0, 0, 0))   # прозорий фон: видно лише картку
        self._bounds()
        wv = ctypes.c_void_p()
        _vcall(ctl, 25, ctypes.POINTER(ctypes.c_void_p))(ctl, ctypes.byref(wv))
        self._wv = wv
        self._settings(wv)
        tok = ctypes.c_int64()
        _vcall(wv, 15, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int64))(
            wv, _handler(_Event, self._on_nav, self._keep), ctypes.byref(tok))
        _vcall(wv, 25, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int64))(
            wv, _handler(_Event, self._on_proc_failed, self._keep), ctypes.byref(tok))
        _vcall(wv, 5, W.LPCWSTR)(wv, self.url)

    def _settings(self, wv):
        s = ctypes.c_void_p()
        if _vcall(wv, 3, ctypes.POINTER(ctypes.c_void_p))(wv, ctypes.byref(s)) != 0 or not s.value:
            return
        for idx in (10, 12, 14, 18):        # рядок стану, DevTools, контекстне меню, Ctrl+колесо — вимкнено
            _vcall(s, idx, ctypes.c_int)(s, 0)
        s3 = _qi(s, IID_SETTINGS3)
        if s3:
            _vcall(s3, 24, ctypes.c_int)(s3, 0)    # без F5 / Ctrl+R / Ctrl+P / Ctrl+F браузера

    def _on_nav(self, sender, args):
        ok = ctypes.c_int()
        _vcall(args, 3, ctypes.POINTER(ctypes.c_int))(args, ctypes.byref(ok))
        if ok.value:
            if self.state == "starting":
                self.state = "ready"
                dc_core.dlog("wv2: ready in %.2fs" % (time.monotonic() - self.started))
            self.ready_evt.set()
        else:
            self._fail("page did not load")

    def _on_proc_failed(self, sender, args):
        kind = ctypes.c_int(-1)
        _vcall(args, 3, ctypes.POINTER(ctypes.c_int))(args, ctypes.byref(kind))
        if kind.value in (0, 1, 2):          # браузер / сторінка впали чи зависли
            self._fail("web process failed (kind %d)" % kind.value)

    def _bounds(self):
        if not self._ctl:
            return
        r = W.RECT()
        user32.GetClientRect(self.hwnd, ctypes.byref(r))
        _vcall(self._ctl, 6, W.RECT)(self._ctl, r)

    def _on_msg(self, msg, wp, lp):
        if msg == WM_RUN:
            while self._cmds:
                fn = self._cmds.popleft()
                try:
                    fn()
                except Exception as e:
                    dc_core.dlog("wv2 cmd fail " + repr(e))
            return 0
        if msg == WM_SIZE:
            self._bounds()
            return 0
        if msg == WM_MOVE:
            if self._ctl:
                _vcall(self._ctl, 23)(self._ctl)    # NotifyParentWindowPositionChanged
            return 0
        if msg == WM_SETFOCUS:
            if self._ctl:
                _vcall(self._ctl, 12, ctypes.c_int)(self._ctl, 0)   # фокус клавіатури — у сторінку
            return 0
        if msg == WM_CLOSE:
            self.on_screen = False
            self._park()                             # Alt+F4: вікно лишається готовим до наступного разу
            self.user_closed = True
            return 0
        if msg == WM_ERASEBKGND:
            return 1
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return None
