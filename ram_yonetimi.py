import tkinter as tk
from tkinter import messagebox
import psutil
import ctypes
from ctypes import wintypes
import os

BG = "#080D18"
PANEL = "#111F33"
TEXT = "#E8F4FF"
MUTED = "#8CA6C2"
CYAN = "#36D9F5"

class LUID(ctypes.Structure):
    _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]

class LUID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = [("Luid", LUID), ("Attributes", wintypes.DWORD)]

class TOKEN_PRIVILEGES(ctypes.Structure):
    _fields_ = [("PrivilegeCount", wintypes.DWORD), ("Privileges", LUID_AND_ATTRIBUTES * 1)]

class SYSTEM_FILECACHE_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("CurrentSize", ctypes.c_size_t),
        ("PeakSize", ctypes.c_size_t),
        ("PageFaultCount", wintypes.ULONG),
        ("MinimumWorkingSet", ctypes.c_size_t),
        ("MaximumWorkingSet", ctypes.c_size_t),
        ("CurrentSizeIncludingTransitionInPages", ctypes.c_size_t),
        ("PeakSizeIncludingTransitionInPages", ctypes.c_size_t),
        ("TransitionRePurposeCount", wintypes.ULONG),
        ("Flags", wintypes.ULONG),
    ]

def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False

def _ayricalik_etkinlestir(yetki_adi):
    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL

    advapi32.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
    advapi32.OpenProcessToken.restype = wintypes.BOOL

    advapi32.LookupPrivilegeValueW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.POINTER(LUID)]
    advapi32.LookupPrivilegeValueW.restype = wintypes.BOOL

    advapi32.AdjustTokenPrivileges.argtypes = [
        wintypes.HANDLE, wintypes.BOOL, ctypes.POINTER(TOKEN_PRIVILEGES),
        wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p
    ]
    advapi32.AdjustTokenPrivileges.restype = wintypes.BOOL

    hToken = wintypes.HANDLE()
    if not advapi32.OpenProcessToken(kernel32.GetCurrentProcess(), 0x0028, ctypes.byref(hToken)):
        return False

    try:
        luid = LUID()
        if not advapi32.LookupPrivilegeValueW(None, yetki_adi, ctypes.byref(luid)):
            return False

        tp = TOKEN_PRIVILEGES()
        tp.PrivilegeCount = 1
        tp.Privileges[0].Luid = luid
        tp.Privileges[0].Attributes = 0x00000002  # SE_PRIVILEGE_ENABLED

        advapi32.AdjustTokenPrivileges(hToken, False, ctypes.byref(tp), 0, None, None)
        return ctypes.get_last_error() == 0
    finally:
        kernel32.CloseHandle(hToken)

def _tum_islemlerin_working_setini_bosalt():
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)

    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    psapi.EmptyWorkingSet.argtypes = [wintypes.HANDLE]
    psapi.EmptyWorkingSet.restype = wintypes.BOOL

    # PROCESS_QUERY_LIMITED_INFORMATION (0x1000) | PROCESS_SET_QUOTA (0x0100)
    erisilebilir_hak = 0x1000 | 0x0100
    for proc in psutil.process_iter(["pid"]):
        pid = proc.info["pid"]
        if pid in (0, 4):
            continue
        hProc = kernel32.OpenProcess(erisilebilir_hak, False, pid)
        if hProc:
            try:
                psapi.EmptyWorkingSet(hProc)
            finally:
                kernel32.CloseHandle(hProc)

def derin_ram_temizligi():
    # Mem Reduct'ın kullandığı çekirdek ayrıcalıklarını etkinleştir
    _ayricalik_etkinlestir("SeProfileSingleProcessPrivilege")
    _ayricalik_etkinlestir("SeIncreaseQuotaPrivilege")
    _ayricalik_etkinlestir("SeDebugPrivilege")

    ntdll = ctypes.WinDLL("ntdll")
    nt_set = ntdll.NtSetSystemInformation
    nt_set.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong]
    nt_set.restype = ctypes.c_long

    # 1. Tüm çalışan programların kullanılmayan Working Set belleğini boşalt
    _tum_islemlerin_working_setini_bosalt()

    # 2. Sistem Dosya Önbelleğini (System File Cache) sıfırla
    sfci = SYSTEM_FILECACHE_INFORMATION()
    sfci.MinimumWorkingSet = ctypes.c_size_t(-1).value
    sfci.MaximumWorkingSet = ctypes.c_size_t(-1).value
    nt_set(21, ctypes.byref(sfci), ctypes.sizeof(sfci))  # SystemFileCacheInformation = 21

    # 3. Modified Page List'i diske yazdır (MemoryFlushModifiedList = 3)
    cmd_modified = ctypes.c_int(3)
    nt_set(80, ctypes.byref(cmd_modified), ctypes.sizeof(cmd_modified))

    # 4. Standby List'i temizle (MemoryPurgeStandbyList = 4)
    cmd_standby = ctypes.c_int(4)
    status = nt_set(80, ctypes.byref(cmd_standby), ctypes.sizeof(cmd_standby))

    # 5. Düşük öncelikli Standby List'i temizle (MemoryPurgeLowPriorityStandbyList = 5)
    cmd_low = ctypes.c_int(5)
    nt_set(80, ctypes.byref(cmd_low), ctypes.sizeof(cmd_low))

    if status < 0:
        raise OSError(f"Windows API hata kodu: 0x{status & 0xFFFFFFFF:08X}")

class RamYonetimi:
    def __init__(self, parent):
        self.parent = parent
        self.labels = {}
        self.build()
        self.refresh()

    def build(self):
        box = tk.Frame(self.parent, bg=PANEL, padx=20, pady=18,
                       highlightthickness=1, highlightbackground="#1B3C58")
        box.pack(fill="x", padx=30, pady=8)
        tk.Label(box, text="BELLEK TELEMETRİSİ", bg=PANEL, fg=CYAN,
                 font=("Consolas", 10, "bold")).pack(anchor="w", pady=(0, 12))
        for key, title in [("total", "Toplam RAM"), ("used", "Kullanılan RAM"),
                           ("available", "Kullanılabilir RAM"), ("percent", "Bellek kullanımı")]:
            row = tk.Frame(box, bg=PANEL)
            row.pack(fill="x", pady=5)
            tk.Label(row, text=title, bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 10)).pack(side="left")
            value = tk.Label(row, text="—", bg=PANEL, fg=TEXT,
                             font=("Segoe UI", 10, "bold"))
            value.pack(side="right")
            self.labels[key] = value
        actions = tk.Frame(self.parent, bg=BG)
        actions.pack(fill="x", padx=30, pady=14)
        tk.Button(actions, text="↻  Bellek bilgilerini yenile", command=self.refresh,
                  bg="#173B55", fg=CYAN, activebackground="#20516E",
                  relief="flat", padx=16, pady=11,
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        tk.Button(actions, text="⚡  Derin Bellek Temizliği (Mem Reduct Modu)", command=self.clean,
                  bg="#164B4A", fg="#75F0CE", activebackground="#1B625F",
                  relief="flat", padx=16, pady=11,
                  font=("Segoe UI", 9, "bold")).pack(side="left")
        self.status = tk.Label(self.parent, text="Hazır.", bg=BG, fg=MUTED,
                               font=("Segoe UI", 9))
        self.status.pack(anchor="w", padx=30, pady=5)
        note = ("Bilgi: Working Set, Sistem Dosya Önbelleği, Modified Page List ve Standby List "
                "birlikte temizlenir. Oyun veya ağır program açmadan önce kullanılması önerilir.")
        tk.Label(self.parent, text=note, bg=BG, fg="#D7B77A",
                 wraplength=820, justify="left", font=("Segoe UI", 9)).pack(anchor="w", padx=30, pady=12)

    def refresh(self):
        m = psutil.virtual_memory()
        gb = lambda n: f"{n / 1024**3:.2f} GB"
        self.labels["total"].config(text=gb(m.total))
        self.labels["used"].config(text=gb(m.used))
        self.labels["available"].config(text=gb(m.available))
        self.labels["percent"].config(text=f"%{m.percent:.1f}")
        self.status.config(text="Bellek bilgileri güncellendi.")

    def clean(self):
        if os.name != "nt":
            messagebox.showerror("Desteklenmiyor", "Bu özellik yalnızca Windows'ta kullanılabilir.")
            return
        if not is_admin():
            messagebox.showwarning("Yönetici izni gerekli",
                "Derin bellek temizliği için uygulamayı yönetici olarak başlatın.")
            return
        try:
            before_used = psutil.virtual_memory().used
            derin_ram_temizligi()
            after_used = psutil.virtual_memory().used
            self.refresh()
            freed_mb = max(0, before_used - after_used) / 1024**2
            self.status.config(text=f"Derin temizlik tamamlandı! Boşaltılan RAM: {freed_mb:.0f} MB")
            messagebox.showinfo("Derin Temizlik Tamamlandı",
                f"Tüm bellek önbellekleri ve çalışma kümeleri temizlendi.\n\n"
                f"Serbest bırakılan RAM: {freed_mb:.0f} MB")
        except Exception as e:
            messagebox.showerror("Temizleme başarısız", str(e))
