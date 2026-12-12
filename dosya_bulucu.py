import os
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

BG="#080D18"; PANEL="#111F33"; TEXT="#E8F4FF"; MUTED="#8CA6C2"; CYAN="#36D9F5"

class DosyaBulucu:
    def __init__(self,parent):
        self.parent=parent
        self.stop_event=threading.Event()
        self.worker=None
        self.build()

    def build(self):
        bar=tk.Frame(self.parent,bg=BG); bar.pack(fill="x",padx=30,pady=4)
        self.query=tk.Entry(bar,font=("Segoe UI",11),bg=PANEL,fg=TEXT,insertbackground=CYAN,
                            relief="flat")
        self.query.pack(side="left",fill="x",expand=True,ipady=10,padx=(0,8))
        self.query.insert(0,"Dosya veya klasör adı...")
        self.path=tk.StringVar(value="C:\\")
        tk.Entry(bar,textvariable=self.path,width=22,font=("Segoe UI",9),bg=PANEL,fg=TEXT,
                 insertbackground=CYAN,relief="flat").pack(side="left",ipady=10,padx=4)
        tk.Button(bar,text="Klasör",command=self.choose_folder,bg="#173B55",fg=CYAN,
                  relief="flat",padx=12,pady=10).pack(side="left",padx=4)
        self.search_btn=tk.Button(bar,text="ARA",command=self.start_search,bg="#12617A",fg="white",
                                  relief="flat",padx=18,pady=10)
        self.search_btn.pack(side="left",padx=4)
        self.stop_btn=tk.Button(bar,text="Durdur",command=self.stop_search,bg="#49313A",fg="white",
                                relief="flat",padx=12,pady=10,state="disabled")
        self.stop_btn.pack(side="left",padx=4)
        self.status=tk.Label(self.parent,text="Everything CLI (es.exe) aranıyor; bulunamazsa klasör taraması kullanılır.",
                             bg=BG,fg=MUTED,anchor="w")
        self.status.pack(fill="x",padx=30,pady=(8,5))
        frame=tk.Frame(self.parent,bg=BG); frame.pack(fill="both",expand=True,padx=30,pady=(0,20))
        self.tree=ttk.Treeview(frame,columns=("name","path"),show="headings")
        self.tree.heading("name",text="Dosya / klasör")
        self.tree.heading("path",text="Tam konum")
        self.tree.column("name",width=260); self.tree.column("path",width=650)
        sy=ttk.Scrollbar(frame,orient="vertical",command=self.tree.yview)
        self.tree.configure(yscrollcommand=sy.set)
        self.tree.pack(side="left",fill="both",expand=True); sy.pack(side="right",fill="y")
        self.tree.bind("<Double-1>",self.open_selected)

    def choose_folder(self):
        folder=filedialog.askdirectory()
        if folder:self.path.set(folder)

    def start_search(self):
        q=self.query.get().strip()
        root=self.path.get().strip()
        if not q or q=="Dosya veya klasör adı...":
            messagebox.showinfo("Bilgi","Aranacak adı yazın."); return
        if not os.path.isdir(root):
            messagebox.showerror("Hata","Geçerli bir klasör seçin."); return
        self.tree.delete(*self.tree.get_children())
        self.stop_event.clear()
        self.search_btn.config(state="disabled"); self.stop_btn.config(state="normal")
        self.status.config(text="Arama başlatıldı...")
        self.worker=threading.Thread(target=self.search_worker,args=(q,root),daemon=True)
        self.worker.start()
        self.parent.after(100,self.poll)

    def search_worker(self,q,root):
        es=shutil.which("es.exe") or shutil.which("es")
        if es:
            try:
                # Everything CLI supports -path to restrict results to a folder.
                cmd=[es,"-path",root,q]
                proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                      text=True,encoding="utf-8",errors="replace")
                count=0
                for line in proc.stdout:
                    if self.stop_event.is_set():
                        proc.terminate(); break
                    path=line.strip()
                    if path:
                        self.parent.after(0,self.add_result,os.path.basename(path),path)
                        count+=1
                        if count>=10000:
                            proc.terminate(); break
                proc.wait(timeout=3)
                self.parent.after(0,self.finished,count,"Everything indeksli araması")
                return
            except Exception:
                pass
        count=0
        for current,dirs,files in os.walk(root,onerror=lambda e:None):
            if self.stop_event.is_set():break
            dirs[:]=[d for d in dirs if not d.startswith("$") and d.lower() not in
                     ("system volume information","$recycle.bin")]
            for name in files:
                if self.stop_event.is_set():break
                if q.casefold() in name.casefold():
                    path=os.path.join(current,name)
                    self.parent.after(0,self.add_result,name,path)
                    count+=1
                    if count>=10000:break
            if count>=10000:break
        self.parent.after(0,self.finished,count,"Klasör taraması")

    def add_result(self,name,path):
        self.tree.insert("","end",values=(name,path))

    def finished(self,count,mode):
        self.search_btn.config(state="normal"); self.stop_btn.config(state="disabled")
        self.status.config(text=f"{mode} tamamlandı · {count} sonuç bulundu (üst sınır 10.000).")

    def stop_search(self):
        self.stop_event.set()
        self.status.config(text="Arama durduruluyor...")

    def poll(self):
        if self.worker and self.worker.is_alive():
            self.parent.after(150,self.poll)

    def open_selected(self,_event=None):
        sel=self.tree.selection()
        if not sel:return
        path=self.tree.item(sel[0],"values")[1]
        try:os.startfile(path)
        except OSError as e:messagebox.showerror("Açılamadı",str(e))
