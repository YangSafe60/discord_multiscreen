import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import win32gui
import win32ui
import win32process
import win32api 
import win32con
import numpy as np
import cv2
import ctypes
import tkinter as tk
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

LOGOTIPO_PATH = "logo.ico"

TEXTS = {
    "PT": {
        "title": "DISCORD MULTI-SCREEN",
        "add_btn": "➕ ADICIONAR NOVA TELA",
        "clear_btn": "🗑️ FECHAR TODAS AS TELAS",
        "no_popout": "Nenhum Pop-out detetado",
        "status_none": "Nenhuma tela ativa",
        "status_active": "Telas Ativas",
        "refresh_tip": "Clique em 🔄",
        "error_cap": "Janela minimizada ou protegida!",
        "roi_title": "Desenhe a área e solte para criar",
        "lang_btn": "EN 🇺🇸"
    },
    "EN": {
        "title": "DISCORD MULTI-SCREEN",
        "add_btn": "➕ ADD NEW SCREEN",
        "clear_btn": "🗑️ CLOSE ALL SCREENS",
        "no_popout": "No Pop-out detected",
        "status_none": "No active screens",
        "status_active": "Active Screens",
        "refresh_tip": "Click on 🔄",
        "error_cap": "Window minimized or protected!",
        "roi_title": "Draw the area and release to create",
        "lang_btn": "PT 🇵🇹"
    }
}

class AreaSelector(tk.Toplevel):
    def __init__(self, bg_image):
        super().__init__()
        self.attributes('-fullscreen', True)
        self.attributes('-topmost', True)
        self.config(cursor="cross")
        
        self.bg_photo = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(bg_image, cv2.COLOR_BGR2RGB)))
        self.canvas = tk.Canvas(self, cursor="cross", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")
        
        self.rect = None
        self.start_x = self.start_y = self.selection = None

        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.bind("<Escape>", lambda e: self.destroy())

    def on_button_press(self, event):
        self.start_x, self.start_y = event.x, event.y
        self.rect = self.canvas.create_rectangle(self.start_x, self.start_y, 1, 1, outline='green', width=2)

    def on_move_press(self, event):
        self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def on_button_release(self, event):
        x1, x2 = min(self.start_x, event.x), max(self.start_x, event.x)
        y1, y2 = min(self.start_y, event.y), max(self.start_y, event.y)
        if (x2 - x1) > 10 and (y2 - y1) > 10:
            self.selection = (x1, y1, x2 - x1, y2 - y1)
        self.destroy()

def listar_janelas_discord():
    janelas = {}
    def callback(hwnd, extra):
        if win32gui.IsWindowVisible(hwnd):
            titulo = win32gui.GetWindowText(hwnd)
            if "Discord" in titulo and not titulo.endswith("| Discord") and titulo != "Discord":
                try:
                    _, pid = win32process.GetWindowThreadProcessId(hwnd)
                    handle = ctypes.windll.kernel32.OpenProcess(0x0400 | 0x0010, False, pid)
                    nome_processo = ctypes.create_string_buffer(260)
                    ctypes.windll.psapi.GetModuleBaseNameA(handle, 0, nome_processo, 260)
                    if "discord" in nome_processo.value.decode('utf-8').lower():
                        janelas[f"📺 {titulo[:40]}"] = hwnd
                except: pass
    win32gui.EnumWindows(callback, None)
    return janelas

def capturar_janela_escondida(hwnd):
    try:
        l, t, r, b = win32gui.GetWindowRect(hwnd)
        w, h = r - l, b - t
        if w <= 0 or h <= 0: return None
        hwndDC = win32gui.GetWindowDC(hwnd)
        mfcDC  = win32ui.CreateDCFromHandle(hwndDC)
        saveDC = mfcDC.CreateCompatibleDC()
        saveBitMap = win32ui.CreateBitmap()
        saveBitMap.CreateCompatibleBitmap(mfcDC, w, h)
        saveDC.SelectObject(saveBitMap)
        ctypes.windll.user32.PrintWindow(hwnd, saveDC.GetSafeHdc(), 2)
        bmpinfo = saveBitMap.GetInfo()
        bmpstr = saveBitMap.GetBitmapBits(True)
        img = np.frombuffer(bmpstr, dtype='uint8')
        img.shape = (bmpinfo['bmHeight'], bmpinfo['bmWidth'], 4)
        win32gui.DeleteObject(saveBitMap.GetHandle())
        saveDC.DeleteDC()
        mfcDC.DeleteDC()
        win32gui.ReleaseDC(hwnd, hwndDC)
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    except: return None

class StreamWindow:
    def __init__(self, parent_hwnd, bbox, title, logo_path):
        self.parent_hwnd, self.bbox = parent_hwnd, bbox
        self.window = tk.Toplevel()
        self.window.title(title)
        self.window.configure(bg="black")
        self.window.geometry(f"{bbox[2]}x{bbox[3]}")
        
        if logo_path and os.path.exists(logo_path):
            try: self.window.wm_iconbitmap(logo_path)
            except: pass

        self.canvas = tk.Canvas(self.window, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.window.bind("<Configure>", self.on_configure)
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.is_active = True
        self.canvas_w, self.canvas_h = bbox[2], bbox[3]

    def on_configure(self, event):
        if self.window.state() == 'zoomed':
            self.window.after_idle(self.apply_perfect_center_zoom)
        else:
            self.canvas_w = event.width
            self.canvas_h = event.height

    def apply_perfect_center_zoom(self):
        try:
            hwnd_win = int(self.window.frame(), 16)
            monitor_handle = win32api.MonitorFromWindow(hwnd_win, win32con.MONITOR_DEFAULTTONEAREST)
            monitor_info = win32api.GetMonitorInfo(monitor_handle)
            
            work_l, work_t, work_r, work_b = monitor_info['Work']
            work_w = work_r - work_l
            work_h = work_b - work_t
            
            title_h = win32api.GetSystemMetrics(win32con.SM_CYCAPTION) + \
                     (win32api.GetSystemMetrics(win32con.SM_CYSIZEFRAME) * 2)
            
            target_w = int(work_w * 0.999)
            target_h = work_h - title_h
            ox = work_l + (work_w // 2) - (target_w // 2)
            oy = work_t 

            self.window.state('normal')
            self.window.geometry(f"{target_w}x{target_h}+{ox}+{oy}")
            self.window.focus_force()
        except:
            self.window.state('normal')

    def update_frame(self, full_frame):
        if not self.is_active: return
        x, y, w, h = self.bbox
        recorte = full_frame[y:y+h, x:x+w]
        if hasattr(self, 'canvas_w') and self.canvas_w > 5:
            resized = cv2.resize(recorte, (self.canvas_w, self.canvas_h), interpolation=cv2.INTER_LANCZOS4)
            img_pil = Image.fromarray(cv2.cvtColor(resized, cv2.COLOR_BGR2RGB))
            img_tk = ImageTk.PhotoImage(image=img_pil)
            self.canvas.delete("all")
            self.canvas.create_image(self.canvas_w//2, self.canvas_h//2, image=img_tk, anchor="center")
            self.window.img_tk = img_tk

    def on_close(self):
        self.is_active = False
        self.window.destroy()

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.lang = "PT"
        self.logo_path = LOGOTIPO_PATH if os.path.exists(LOGOTIPO_PATH) else None
        self.title("Discord Multiplier Pro")
        self.geometry("500x420")
        if self.logo_path:
            try: self.wm_iconbitmap(self.logo_path)
            except: pass

        self.telas_ativas, self.contador, self.em_config = [], 1, False
        self.janelas_dict = {}

        self.btn_lang = ctk.CTkButton(self, text=TEXTS[self.lang]["lang_btn"], width=60, fg_color="transparent", border_width=1, command=self.toggle_lang)
        self.btn_lang.pack(anchor="ne", padx=10, pady=10)

        self.label_titulo = ctk.CTkLabel(self, text=TEXTS[self.lang]["title"], font=ctk.CTkFont(size=22, weight="bold"))
        self.label_titulo.pack(pady=(5, 15))

        self.frame_top = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_top.pack(fill="x", padx=25, pady=10)
        self.frame_top.grid_columnconfigure(0, weight=1)
        self.combo = ctk.CTkComboBox(self.frame_top, values=[TEXTS[self.lang]["refresh_tip"]])
        self.combo.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        ctk.CTkButton(self.frame_top, text="🔄", width=45, command=self.refresh).grid(row=0, column=1)

        self.btn_add = ctk.CTkButton(self, text=TEXTS[self.lang]["add_btn"], font=ctk.CTkFont(size=14, weight="bold"), height=55, command=self.add_screen)
        self.btn_add.pack(fill="x", padx=30, pady=10)

        self.btn_clear = ctk.CTkButton(self, text=TEXTS[self.lang]["clear_btn"], fg_color="#d9534f", hover_color="#c9302c", height=38, command=self.clear_all)
        self.btn_clear.pack(fill="x", padx=30, pady=5)

        self.status_lbl = ctk.CTkLabel(self, text=TEXTS[self.lang]["status_none"], text_color="gray")
        self.status_lbl.pack(pady=20)

        self.refresh()
        self.loop_update()

    def toggle_lang(self):
        self.lang = "EN" if self.lang == "PT" else "PT"
        self.update_ui_texts()

    def update_ui_texts(self):
        t = TEXTS[self.lang]
        self.btn_lang.configure(text=t["lang_btn"])
        self.label_titulo.configure(text=t["title"])
        self.btn_add.configure(text=t["add_btn"])
        self.btn_clear.configure(text=t["clear_btn"])
        self.refresh()

    def refresh(self):
        self.janelas_dict = listar_janelas_discord()
        nomes = list(self.janelas_dict.keys())
        t = TEXTS[self.lang]
        self.combo.configure(values=nomes if nomes else [t["no_popout"]])
        self.combo.set(nomes[0] if nomes else t["no_popout"])

    def add_screen(self):
        sel = self.combo.get()
        if sel not in self.janelas_dict: return
        hwnd = self.janelas_dict[sel]
        frame = capturar_janela_escondida(hwnd)
        if frame is None:
            messagebox.showerror("Error", TEXTS[self.lang]["error_cap"])
            return

        self.em_config = True
        selector = AreaSelector(frame)
        self.wait_window(selector)
        self.em_config = False

        if selector.selection:
            self.telas_ativas.append(StreamWindow(hwnd, selector.selection, f"Stream {self.contador}", self.logo_path))
            self.contador += 1

    def loop_update(self):
        self.telas_ativas = [t for t in self.telas_ativas if t.is_active]
        if self.telas_ativas and not self.em_config:
            hwnds = set(t.parent_hwnd for t in self.telas_ativas)
            shots = {h: capturar_janela_escondida(h) for h in hwnds}
            for t in self.telas_ativas:
                f = shots.get(t.parent_hwnd)
                if f is not None: t.update_frame(f)
        
        t = TEXTS[self.lang]
        txt = f"{len(self.telas_ativas)} {t['status_active']}" if self.telas_ativas else t["status_none"]
        self.status_lbl.configure(text=txt)
        self.after(30, self.loop_update)

    def clear_all(self):
        for t in self.telas_ativas: t.on_close()
        self.telas_ativas, self.contador = [], 1

if __name__ == "__main__":
    App().mainloop()