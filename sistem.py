import platform
import psutil

try:
    from HardwareMonitor.Hardware import Computer
    _HW = True
except ImportError:
    _HW = False

class SensorOkuyucu:
    def __init__(self):
        self.comp = None
        if _HW:
            try:
                self.comp = Computer()
                self.comp.IsCpuEnabled = True
                self.comp.IsGpuEnabled = True
                self.comp.Open()
            except Exception:
                self.comp = None

    def sicakliklar(self):
        cpu_t = gpu_t = None
        if not self.comp:
            return cpu_t, gpu_t
        try:
            for hw in self.comp.Hardware:
                hw.Update()
                t = str(hw.HardwareType)
                if "Cpu" in t and cpu_t is None:
                    for s in hw.Sensors:
                        if str(s.SensorType) == "Temperature" and s.Value is not None:
                            cpu_t = float(s.Value)
                            if any(k in str(s.Name).lower() for k in ("package", "tctl", "core")):
                                break
                elif "Gpu" in t and gpu_t is None:
                    for s in hw.Sensors:
                        if str(s.SensorType) == "Temperature" and s.Value is not None:
                            gpu_t = float(s.Value)
                            break
        except Exception:
            pass
        return cpu_t, gpu_t

    def kapat(self):
        if self.comp:
            try:
                self.comp.Close()
            except Exception:
                pass

_okuyucu = SensorOkuyucu()

def donanim_sicakliklari():
    return _okuyucu.sicakliklar()

def donanim_kapat():
    _okuyucu.kapat()

def sistem_ozeti():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("C:\\")
    ct, gt = donanim_sicakliklari()
    return {
        "cpu": psutil.cpu_percent(interval=None),
        "cpu_temp": ct,
        "gpu_temp": gt,
        "ram_percent": mem.percent,
        "ram_used": mem.used / 1024**3,
        "ram_total": mem.total / 1024**3,
        "disk_percent": disk.percent,
        "disk_free": disk.free / 1024**3,
        "os": f"{platform.system()} {platform.release()}",
        "cores": psutil.cpu_count(logical=True) or 0
    }
def detayli_donanim_bilgisi():
    sonuc = []
    if not _okuyucu.comp:
        return "Donanım sensörlerine erişilemedi. Yönetici izni ve PawnIO sürücüsünü kontrol edin."
    try:
        for hw in _okuyucu.comp.Hardware:
            hw.Update()
            t = str(hw.HardwareType)
            if "Cpu" in t or "Gpu" in t:
                satirlar = [f"▶ {hw.Name}"]
                for s in hw.Sensors:
                    if s.Value is None:
                        continue
                    st = str(s.SensorType)
                    if st == "Temperature":
                        satirlar.append(f"   • Sıcaklık ({s.Name}): {s.Value:.1f} °C")
                    elif st == "Load" and ("total" in str(s.Name).lower() or "core" in str(s.Name).lower()):
                        satirlar.append(f"   • Yük ({s.Name}): %{s.Value:.0f}")
                    elif st == "Clock" and ("core" in str(s.Name).lower() or "graphics" in str(s.Name).lower()):
                        satirlar.append(f"   • Saat Hızı ({s.Name}): {s.Value:.0f} MHz")
                sonuc.append("\n".join(satirlar))
    except Exception as e:
        return f"Sensör okuma hatası: {e}"
    return "\n\n".join(sonuc) if sonuc else "Uyumlu CPU/GPU sensörü bulunamadı."
