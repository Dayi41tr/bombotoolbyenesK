import tkinter as tk
import platform
import subprocess
import json
from sistem import detayli_donanim_bilgisi

class GPUIzleyici:
    def __init__(self, parent):
        self.parent = parent
        self.build()

    def build(self):
        # Üst Kutu: Statik GPU Bilgisi
        box = tk.Frame(self.parent, bg="#111F33", padx=20, pady=18,
                       highlightthickness=1, highlightbackground="#1B3C58")
        box.pack(fill="x", padx=30, pady=8)
        tk.Label(box, text="GPU DONANIM BİLGİSİ", bg="#111F33", fg="#36D9F5",
                 font=("Consolas", 10, "bold")).pack(anchor="w")
        self.info = tk.Label(box, text="", bg="#111F33", fg="#E8F4FF",
                             justify="left", font=("Consolas", 9))
        self.info.pack(anchor="w", pady=(8, 0))

        # Alt Kutu: Canlı PawnIO Sensör Verileri
        sensor_box = tk.Frame(self.parent, bg="#111F33", padx=20, pady=18,
                              highlightthickness=1, highlightbackground="#1B3C58")
        sensor_box.pack(fill="both", expand=True, padx=30, pady=8)
        tk.Label(sensor_box, text="CANLI DONANIM SENSÖRLERİ (PAWNIO)", bg="#111F33", fg="#4BE0AE",
                 font=("Consolas", 10, "bold")).pack(anchor="w")
        self.sensor_info = tk.Label(sensor_box, text="Sensörler okunuyor...", bg="#111F33", fg="#E8F4FF",
                                    justify="left", font=("Consolas", 9))
        self.sensor_info.pack(anchor="w", pady=(8, 0))

        tk.Button(self.parent, text="Bilgileri yenile", command=self.read_gpu,
                  bg="#173B55", fg="#36D9F5", relief="flat", padx=15, pady=9).pack(anchor="w", padx=30, pady=(4, 15))

        self.read_gpu()
        self.canli_guncelle()

    def read_gpu(self):
        if platform.system() != "Windows":
            self.info.config(text="Bu modül Windows için hazırlanmıştır.")
            return
        try:
            cmd = ("Get-CimInstance Win32_VideoController | "
                   "Select-Object Name,DriverVersion,AdapterRAM | ConvertTo-Json")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                               capture_output=True, text=True, timeout=8,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            data = json.loads(r.stdout) if r.stdout.strip() else []
            if isinstance(data, dict):
                data = [data]
            lines = []
            for item in data:
                ram = item.get("AdapterRAM")
                ram_text = f"{ram/1024**3:.2f} GB" if isinstance(ram, (int, float)) else "Bilinmiyor"
                lines.append(f"GPU: {item.get('Name', 'Bilinmiyor')}  |  Sürücü: {item.get('DriverVersion', 'Bilinmiyor')}  |  Bellek: {ram_text}")
            self.info.config(text="\n".join(lines) if lines else "GPU bilgisi alınamadı.")
        except Exception as e:
            self.info.config(text=f"GPU bilgisi alınamadı: {e}")

    def canli_guncelle(self):
        if hasattr(self, "sensor_info") and self.sensor_info.winfo_exists():
            self.sensor_info.config(text=detayli_donanim_bilgisi())
            self.parent.after(1500, self.canli_guncelle)
