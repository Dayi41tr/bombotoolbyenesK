import tkinter as tk
from tkinter import ttk, messagebox
import psutil

BG="#080D18"; PANEL="#111F33"; PANEL2="#172B43"; TEXT="#E8F4FF"; MUTED="#8CA6C2"; CYAN="#36D9F5"

class IslemYoneticisi:
    def __init__(self, parent):
        self.parent = parent
        self.sort_key = "name"
        self.reverse = False
        self.snapshot = []
        self.build()
        self.refresh()

    def build(self):
        bar = tk.Frame(self.parent, bg=BG)
        bar.pack(fill="x", padx=30, pady=5)
        tk.Label(bar, text="Sıralama:", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left", padx=(0, 8))
        self.sort_choice = tk.StringVar(value="İşlem adı (A-Z)")
        choice = ttk.Combobox(bar, textvariable=self.sort_choice, state="readonly", width=24,
                              values=["İşlem adı (A-Z)", "İşlem adı (Z-A)",
                                      "CPU kullanımı (yüksek-düşük)", "CPU kullanımı (düşük-yüksek)",
                                      "RAM kullanımı (yüksek-düşük)", "RAM kullanımı (düşük-yüksek)"])
        choice.pack(side="left")
        choice.bind("<<ComboboxSelected>>", lambda e: self.sort_and_render())
        tk.Button(bar, text="Listeyi yenile", command=self.refresh, bg="#173B55",
                  fg=CYAN, relief="flat", padx=13, pady=8).pack(side="left", padx=8)
        tk.Button(bar, text="Seçili işlemi sonlandır", command=self.terminate,
                  bg="#633744", fg="#FFDDE4", relief="flat", padx=13, pady=8).pack(side="left")
        self.status = tk.Label(bar, text="", bg=BG, fg=MUTED)
        self.status.pack(side="right")
        frame = tk.Frame(self.parent, bg=BG)
        frame.pack(fill="both", expand=True, padx=30, pady=(8, 20))
        cols=("pid","name","cpu","ram")
        self.tree=ttk.Treeview(frame, columns=cols, show="headings")
        for col,title,width in [("pid","PID",80),("name","İşlem adı",380),("cpu","CPU (%)",110),("ram","RAM (MB)",130)]:
            self.tree.heading(col,text=title,command=lambda c=col:self.sort_by_column(c))
            self.tree.column(col,width=width,anchor="w" if col=="name" else "center")
        sy=ttk.Scrollbar(frame,orient="vertical",command=self.tree.yview)
        self.tree.configure(yscrollcommand=sy.set)
        self.tree.pack(side="left",fill="both",expand=True); sy.pack(side="right",fill="y")
        tk.Label(self.parent, text="Başlıklara tıklayarak da sıralayabilirsiniz. CPU değerleri örnekleme aralığına göre değişir.",
                 bg=BG,fg="#68839F",font=("Segoe UI",8)).pack(anchor="w",padx=30,pady=(0,8))

    def refresh(self):
        rows=[]
        for proc in psutil.process_iter(["pid","name","memory_info"]):
            try:
                info=proc.info
                mem=info["memory_info"].rss/1024**2 if info["memory_info"] else 0
                cpu=proc.cpu_percent(interval=None)
                rows.append({"pid":info["pid"],"name":info["name"] or "Bilinmiyor","cpu":cpu,"ram":mem})
            except (psutil.NoSuchProcess,psutil.AccessDenied,psutil.ZombieProcess):
                continue
        self.snapshot=rows
        self.sort_and_render()

    def sort_by_column(self,col):
        if col=="name":
            self.sort_key="name"
        elif col=="cpu":
            self.sort_key="cpu"
        elif col=="ram":
            self.sort_key="ram"
        else:
            self.sort_key="pid"
        self.reverse = not self.reverse
        self.sort_and_render()

    def sort_and_render(self):
        label=self.sort_choice.get()
        mapping={
            "İşlem adı (A-Z)":("name",False),
            "İşlem adı (Z-A)":("name",True),
            "CPU kullanımı (yüksek-düşük)":("cpu",True),
            "CPU kullanımı (düşük-yüksek)":("cpu",False),
            "RAM kullanımı (yüksek-düşük)":("ram",True),
            "RAM kullanımı (düşük-yüksek)":("ram",False),
        }
        if label in mapping:
            self.sort_key,self.reverse=mapping[label]
        rows=sorted(self.snapshot,key=lambda x: x[self.sort_key] if self.sort_key!="name" else x["name"].casefold(),
                    reverse=self.reverse)
        self.tree.delete(*self.tree.get_children())
        for p in rows:
            self.tree.insert("","end",values=(p["pid"],p["name"],f"{p['cpu']:.1f}",f"{p['ram']:.1f}"))
        self.status.config(text=f"{len(rows)} işlem")

    def terminate(self):
        sel=self.tree.selection()
        if not sel:
            messagebox.showinfo("Bilgi","Önce listeden bir işlem seçin."); return
        values=self.tree.item(sel[0],"values")
        pid=int(values[0]); name=values[1]
        if pid in (0,4):
            messagebox.showwarning("Koruma","Kritik sistem işlemi bu arayüzden sonlandırılamaz."); return
        if not messagebox.askyesno("İşlem sonlandırma",
             f"{name} (PID: {pid}) sonlandırılsın mı?\nKaydedilmemiş veriler kaybolabilir."):
            return
        try:
            psutil.Process(pid).terminate()
            messagebox.showinfo("Bilgi","Sonlandırma isteği gönderildi.")
            self.refresh()
        except psutil.AccessDenied:
            messagebox.showerror("Erişim engellendi","Bu işlem için yönetici izni gerekebilir.")
        except psutil.NoSuchProcess:
            messagebox.showinfo("Bilgi","İşlem zaten kapanmış.")
        except Exception as e:
            messagebox.showerror("Hata",str(e))
