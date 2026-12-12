import tkinter as tk
from tkinter import ttk
import psutil
import subprocess
import shutil
from sistem import donanim_sicakliklari
from ram_yonetimi import derin_ram_temizligi

BG, PANEL, CYAN, TEXT, MUTED = "#091321", "#102238", "#45DDF5", "#EAF6FF", "#91A9C2"

class MiniPanel:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Bombotool Live")
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.opacity = tk.DoubleVar(value=0.92)
        self.position = tk.StringVar(value="Sağ üst")
        self.show_cpu = tk.BooleanVar(value=True)
        self.show_gpu = tk.BooleanVar(value=True)
        self.show_ram = tk.BooleanVar(value=True)
        self.show_cpu_temp = tk.BooleanVar(value=True)
        self.show_gpu_temp = tk.BooleanVar(value=True)
        self.values = {}
        self._drag = None
        self._build()
        self.place()
        self._tick()

    def _build(self):
        self.win.configure(bg=BG)
        self.win.attributes("-alpha", self.opacity.get())
        self.header = tk.Frame(self.win, bg="#16334D", padx=10, pady=7)
        self.header.pack(fill="x")
        tk.Label(self.header, text="BOMBOTOOL // LIVE", bg="#16334D", fg=CYAN, font=("Consolas", 9, "bold")).pack(side="left")
        tk.Button(self.header, text="⚙", command=self.settings, bg="#16334D", fg=TEXT, relief="flat", bd=0, cursor="hand2").pack(side="right")
        tk.Button(self.header, text="—", command=self.hide, bg="#16334D", fg=TEXT, relief="flat", bd=0, cursor="hand2").pack(side="right", padx=(0, 8))
        self.body = tk.Frame(self.win, bg=BG, padx=12, pady=9)
        self.body.pack(fill="both")
        for key, label in [("cpu", "CPU"), ("gpu", "GPU"), ("ram", "RAM"), ("cpu_temp", "CPU SICAKLIK"), ("gpu_temp", "GPU SICAKLIK")]:
            row = tk.Frame(self.body, bg=BG)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, width=14, anchor="w", bg=BG, fg=MUTED, font=("Consolas", 8, "bold")).pack(side="left")
            value = tk.Label(row, text="—", anchor="e", bg=BG, fg=TEXT, font=("Segoe UI", 10, "bold"))
            value.pack(side="right")
            self.values[key] = (row, value)
        self.clean_btn = tk.Button(self.body, text="⚡ RAM TEMİZLE", command=self.clean_ram_now, bg="#164B4A", fg="#75F0CE", activebackground="#1B625F", activeforeground="white", relief="flat", bd=0, pady=5, cursor="hand2", font=("Consolas", 8, "bold"))
        self.clean_btn.pack(fill="x", pady=(7, 1))
        for widget in (self.header, self.body):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._drag_move)
        for child in self.header.winfo_children():
            if isinstance(child, tk.Label):
                child.bind("<ButtonPress-1>", self._start_drag)
                child.bind("<B1-Motion>", self._drag_move)

    def clean_ram_now(self):
        try:
            before = psutil.virtual_memory().used
            derin_ram_temizligi()
            after = psutil.virtual_memory().used
            freed = max(0, before - after) / 1024**2
            self.clean_btn.config(text=f"✓ {freed:.0f} MB BOŞALTILDI", bg="#175E49")
            self._tick()
            self.root.after(2500, lambda: self.clean_btn.config(text="⚡ RAM TEMİZLE", bg="#164B4A") if self.clean_btn.winfo_exists() else None)
        except Exception:
            self.clean_btn.config(text="✕ HATA OLUŞTU", bg="#5E232D")
            self.root.after(2000, lambda: self.clean_btn.config(text="⚡ RAM TEMİZLE", bg="#164B4A") if self.clean_btn.winfo_exists() else None)

    def _start_drag(self, event):
        self._drag = (event.x_root - self.win.winfo_x(), event.y_root - self.win.winfo_y())

    def _drag_move(self, event):
        if self._drag:
            self.win.geometry(f"+{event.x_root-self._drag[0]}+{event.y_root-self._drag[1]}")

    def place(self):
        self.win.update_idletasks()
        w, h = self.win.winfo_width(), self.win.winfo_height()
        sw, sh = self.win.winfo_screenwidth(), self.win.winfo_screenheight()
        p = self.position.get()
        x = 18 if "Sol" in p else sw - w - 18
        y = 18 if "üst" in p else sh - h - 70
        self.win.geometry(f"+{x}+{y}")

    def hide(self):
        self.win.withdraw()

    def show(self):
        self.win.deiconify()
        self.win.attributes("-topmost", True)
        self.place()

    def settings(self):
        dlg = tk.Toplevel(self.win)
        dlg.title("Bombotool Panel Ayarları")
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.attributes("-topmost", True)
        box = tk.Frame(dlg, bg=BG, padx=18, pady=14)
        box.pack(fill="both", expand=True)
        tk.Label(box, text="GÖSTERİLECEK VERİLER", bg=BG, fg=CYAN, font=("Consolas", 9, "bold")).pack(anchor="w", pady=(0, 7))
        for var, label in [(self.show_cpu, "CPU kullanımı"), (self.show_gpu, "GPU kullanımı"), (self.show_ram, "RAM kullanımı"), (self.show_cpu_temp, "CPU sıcaklığı"), (self.show_gpu_temp, "GPU sıcaklığı")]:
            tk.Checkbutton(box, text=label, variable=var, bg=BG, fg=TEXT, activebackground=BG, activeforeground=CYAN, selectcolor=PANEL, font=("Segoe UI", 9)).pack(anchor="w")
        tk.Label(box, text="KONUM", bg=BG, fg=CYAN, font=("Consolas", 9, "bold")).pack(anchor="w", pady=(12, 4))
        ttk.Combobox(box, textvariable=self.position, values=["Sağ üst", "Sol üst", "Sağ alt", "Sol alt"], state="readonly", width=18).pack(anchor="w")
        tk.Label(box, text="OPAKLIK", bg=BG, fg=CYAN, font=("Consolas", 9, "bold")).pack(anchor="w", pady=(12, 4))
        tk.Scale(box, from_=0.45, to=1.0, resolution=0.05, orient="horizontal", variable=self.opacity, bg=BG, fg=TEXT, troughcolor=PANEL, highlightthickness=0, command=lambda v: self.win.attributes("-alpha", float(v))).pack(fill="x")
        tk.Button(box, text="UYGULA", command=lambda: (self._apply_visibility(), self.place(), dlg.destroy()), bg="#17435D", fg=CYAN, relief="flat", padx=18, pady=8).pack(anchor="e", pady=(12, 0))

    def _apply_visibility(self):
        self.clean_btn.pack_forget()
        for key, var in [("cpu", self.show_cpu), ("gpu", self.show_gpu), ("ram", self.show_ram), ("cpu_temp", self.show_cpu_temp), ("gpu_temp", self.show_gpu_temp)]:
            row, _ = self.values[key]
            if var.get(): row.pack(fill="x", pady=3)
            else: row.pack_forget()
        self.clean_btn.pack(fill="x", pady=(7, 1))

    def _stats(self):
        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()
        gpu = gpu_temp = None
        if shutil.which("nvidia-smi"):
            try:
                r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,temperature.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=2, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                parts = r.stdout.strip().split(",")
                if len(parts) >= 2:
                    gpu, gpu_temp = float(parts[0].strip()), float(parts[1].strip())
            except Exception:
                pass
        cpu_temp, sensor_gpu = donanim_sicakliklari()
        return cpu, gpu, mem.percent, cpu_temp, gpu_temp if gpu_temp is not None else sensor_gpu

    def _tick(self):
        try:
            cpu, gpu, ram, ct, gt = self._stats()
            data = {"cpu": f"{cpu:.0f}%", "gpu": f"{gpu:.0f}%" if gpu is not None else "Desteklenmiyor", "ram": f"{ram:.0f}%", "cpu_temp": f"{ct:.0f} °C" if ct is not None else "Sensör yok", "gpu_temp": f"{gt:.0f} °C" if gt is not None else "Sensör yok"}
            for key, val in data.items():
                self.values[key][1].config(text=val)
            self._apply_visibility()
        except Exception:
            pass
        self.root.after(1800, self._tick)
