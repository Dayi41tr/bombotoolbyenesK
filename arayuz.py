import tkinter as tk
from tkinter import ttk
import threading
from sistem import sistem_ozeti, donanim_kapat
from dosya_bulucu import DosyaBulucu
from islem_yoneticisi import IslemYoneticisi
from ram_yonetimi import RamYonetimi
from gpu_izleyici import GPUIzleyici
from mini_panel import MiniPanel

BG, SIDEBAR, PANEL, PANEL2 = "#080D18", "#0D1626", "#111F33", "#172B43"
TEXT, MUTED, CYAN, GREEN = "#E8F4FF", "#8CA6C2", "#36D9F5", "#4BE0AE"

class NexusApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bombotool  |  by Enes K")
        self.root.geometry("1180x760")
        self.root.minsize(940, 620)
        self.root.configure(bg=BG)
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", background=PANEL, foreground=TEXT, fieldbackground=PANEL, rowheight=29, borderwidth=0, font=("Segoe UI", 9))
        self.style.configure("Treeview.Heading", background=PANEL2, foreground=CYAN, relief="flat", padding=9, font=("Segoe UI", 9, "bold"))
        self.style.map("Treeview", background=[("selected", "#174B68")], foreground=[("selected", "#FFFFFF")])
        self.style.configure("Vertical.TScrollbar", background=PANEL2, troughcolor=BG, bordercolor=BG, arrowcolor=CYAN)
        self.build_shell()
        self.mini_panel = MiniPanel(self.root)
        self._setup_tray()
        self.root.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)
        self.root.bind("<Unmap>", self._on_minimize)
        self.show_dashboard()
        self.refresh_dashboard()

    def _setup_tray(self):
        try:
            import pystray
            from PIL import Image, ImageDraw
            img = Image.new("RGBA", (64, 64), (8, 13, 24, 255))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((7, 7, 57, 57), radius=12, fill=(17, 42, 65, 255), outline=(54, 217, 245, 255), width=3)
            d.text((18, 22), "B", fill=(54, 217, 245, 255))
            menu = pystray.Menu(
                pystray.MenuItem("Bombotool'u aç", lambda i, it: self.root.after(0, self.restore_from_tray), default=True),
                pystray.MenuItem("Mini paneli göster/gizle", lambda i, it: self.root.after(0, self.toggle_mini_panel)),
                pystray.MenuItem("Çıkış", lambda i, it: self.root.after(0, self.quit_app))
            )
            self.tray_icon = pystray.Icon("Bombotool", img, "Bombotool — Enes K", menu)
            threading.Thread(target=self.tray_icon.run, daemon=True).start()
        except Exception:
            self.tray_icon = None

    def minimize_to_tray(self):
        self.root.withdraw()

    def _on_minimize(self, event):
        if event.widget == self.root and self.root.state() == "iconic":
            self.root.after(150, self.root.withdraw)

    def restore_from_tray(self):
        self.root.deiconify()
        self.root.state("normal")
        self.root.lift()

    def toggle_mini_panel(self):
        if self.mini_panel.win.state() == "withdrawn": self.mini_panel.show()
        else: self.mini_panel.hide()

    def quit_app(self):
        donanim_kapat()
        try:
            if self.tray_icon: self.tray_icon.stop()
        except Exception: pass
        self.root.destroy()

    def build_shell(self):
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="BOMBOTOOL", bg=SIDEBAR, fg=CYAN, font=("Segoe UI", 21, "bold")).pack(anchor="w", padx=22, pady=(28, 0))
        tk.Label(self.sidebar, text="B Y   E N E S   K", bg=SIDEBAR, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=24, pady=(2, 26))
        tk.Frame(self.sidebar, bg="#1B3A53", height=1).pack(fill="x", padx=18, pady=(0, 16))
        items = [("⌂", "Kontrol Merkezi", self.show_dashboard), ("⌕", "Akıllı Dosya Arama", self.show_files), ("▤", "İşlem Laboratuvarı", self.show_processes), ("◈", "Bellek Optimizasyonu", self.show_ram), ("◉", "Donanım Tarayıcı", self.show_hardware)]
        for icon, label, cmd in items:
            tk.Button(self.sidebar, text=f"  {icon}   {label}", command=cmd, anchor="w", bg=SIDEBAR, fg=TEXT, activebackground="#15334A", activeforeground=CYAN, relief="flat", bd=0, font=("Segoe UI", 10, "bold"), padx=16, pady=15, cursor="hand2").pack(fill="x", padx=10, pady=3)
        tk.Frame(self.sidebar, bg="#1B3A53", height=1).pack(fill="x", padx=18, pady=18)
        tk.Label(self.sidebar, text="BOMBOTOOL  •  Enes K", bg=SIDEBAR, fg="#5E7894", font=("Consolas", 8, "bold")).pack(side="bottom", pady=20)
        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="right", fill="both", expand=True)
        self.topline = tk.Frame(self.main, bg=BG, height=42)
        self.topline.pack(fill="x", padx=30, pady=(17, 0))
        tk.Label(self.topline, text="● SİSTEM BAĞLANTISI AKTİF", bg=BG, fg=GREEN, font=("Consolas", 8, "bold")).pack(side="left")
        tk.Label(self.topline, text="BOMBOTOOL // DEVELOPED BY ENES K", bg=BG, fg="#56718F", font=("Consolas", 8)).pack(side="right")

    def clear(self):
        for w in self.main.winfo_children():
            if w is not self.topline: w.destroy()
        self.topline.pack_forget()
        self.topline.pack(fill="x", padx=30, pady=(17, 0))

    def header(self, title, subtitle):
        f = tk.Frame(self.main, bg=BG)
        f.pack(fill="x", padx=30, pady=(22, 18))
        tk.Label(f, text=title, bg=BG, fg=TEXT, font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(f, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(5, 0))

    def make_card(self, parent, title, value, hint):
        box = tk.Frame(parent, bg=PANEL, highlightthickness=1, highlightbackground="#1B3C58", padx=17, pady=15)
        tk.Label(box, text=title.upper(), bg=PANEL, fg=MUTED, font=("Consolas", 8, "bold")).pack(anchor="w")
        val = tk.Label(box, text=value, bg=PANEL, fg=CYAN, font=("Segoe UI", 22, "bold"))
        val.pack(anchor="w", pady=(8, 2))
        tk.Label(box, text=hint, bg=PANEL, fg="#68839F", font=("Segoe UI", 8)).pack(anchor="w")
        return box, val

    def show_dashboard(self):
        self.clear()
        self.header("Kontrol Merkezi", "Sistem durumunu gerçek zamanlı izleyin.")
        row = tk.Frame(self.main, bg=BG)
        row.pack(fill="x", padx=30)
        self.cpu_card, self.cpu_value = self.make_card(row, "İşlemci / CPU", "—", "Anlık kullanım ve sıcaklık")
        self.ram_card, self.ram_value = self.make_card(row, "Bellek / RAM", "—", "Kullanım ve kapasite")
        self.disk_card, self.disk_value = self.make_card(row, "Sistem Depolama", "—", "C: sürücüsü")
        for c in (self.cpu_card, self.ram_card, self.disk_card): c.pack(side="left", fill="both", expand=True, padx=(0, 12))
        lower = tk.Frame(self.main, bg=BG)
        lower.pack(fill="both", expand=True, padx=30, pady=22)
        left = tk.Frame(lower, bg=PANEL, padx=20, pady=18, highlightthickness=1, highlightbackground="#1B3C58")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(left, text="SİSTEM DURUMU", bg=PANEL, fg=CYAN, font=("Consolas", 10, "bold")).pack(anchor="w")
        tk.Label(left, text="Bombotool çevrimiçi.", bg=PANEL, fg=TEXT, font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(16, 5))
        tk.Label(left, text="Enes K tarafından geliştirildi. Kaynak kullanımı canlı olarak güncellenir.", bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        right = tk.Frame(lower, bg=PANEL, padx=20, pady=18, highlightthickness=1, highlightbackground="#1B3C58")
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))
        tk.Label(right, text="HIZLI ERİŞİM", bg=PANEL, fg=CYAN, font=("Consolas", 10, "bold")).pack(anchor="w")
        for label, cmd in [("Dosya aramayı aç", self.show_files), ("İşlemleri görüntüle", self.show_processes), ("RAM yönetimini aç", self.show_ram)]:
            tk.Button(right, text="›  " + label, command=cmd, anchor="w", bg=PANEL2, fg=TEXT, activebackground="#174B68", activeforeground=CYAN, relief="flat", padx=12, pady=11, font=("Segoe UI", 9, "bold")).pack(fill="x", pady=5)
        self.dashboard_note = tk.Label(self.main, text="", bg=BG, fg="#68839F", font=("Consolas", 8))
        self.dashboard_note.pack(anchor="w", padx=30, pady=(0, 12))

    def refresh_dashboard(self):
        if hasattr(self, "cpu_value") and self.cpu_value.winfo_exists():
            try:
                s = sistem_ozeti()
                temp = f"  |  {s['cpu_temp']:.0f} °C" if s.get("cpu_temp") is not None else ""
                self.cpu_value.config(text=f"{s['cpu']:.0f}%{temp}")
                self.ram_value.config(text=f"{s['ram_percent']:.0f}%  |  {s['ram_used']:.1f}/{s['ram_total']:.1f} GB")
                self.disk_value.config(text=f"{s['disk_percent']:.0f}%  |  {s['disk_free']:.1f} GB boş")
                self.dashboard_note.config(text=f"{s['os']}   •   Mantıksal işlemci: {s['cores']}   •   Bombotool by Enes K")
            except Exception: pass
        self.root.after(1100, self.refresh_dashboard)

    def show_files(self):
        self.clear()
        self.header("Akıllı Dosya Arama", "Everything CLI (es.exe) varsa indeksli arama kullanılır.")
        DosyaBulucu(self.main)

    def show_processes(self):
        self.clear()
        self.header("İşlem Laboratuvarı", "İşlemleri ada, CPU veya RAM kullanımına göre sıralayın.")
        IslemYoneticisi(self.main)

    def show_ram(self):
        self.clear()
        self.header("Bellek Optimizasyonu", "Derin bellek temizliği ve telemetri.")
        RamYonetimi(self.main)

    def show_hardware(self):
        self.clear()
        self.header("Donanım Tarayıcı", "Ekran kartı ve sistem donanım bilgileri.")
        GPUIzleyici(self.main)
