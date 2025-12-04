
#mamol
from camare import CameraStream
import cv2
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk



# -------------------------
#  COLORES / ESTILO
# -------------------------
BG = "#1b1f27"              # Fondo general estilo web dark moderno
PANEL = "#232833"           # Panels tipo tarjetas
TEXT = "#f8f9fa"

GREEN = "#2ecc71"
RED = "#e74c3c"
YELLOW = "#f1c40f"

ACCENT = "#ff7a18"
OK = "#2ecc71"
SUB = "#AAB0B6"

BTN_BG = "#3b4252"
BTN_ACTIVE = "#4c566a"

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_SUB = ("Segoe UI", 10)
FONT_VAL = ("Segoe UI", 24, "bold")
FONT_BTN = ("Segoe UI", 12, "bold")


# -------------------------
#  INTERFAZ TKINTER
# -------------------------
class App:
    def __init__(self, root):
        self.root = root
        root.title("Avocado Vision System")
        root.geometry("1200x780")
        root.configure(bg=BG)

        # Estilo botones - más coloridos
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TButton",
            font=FONT_BTN,
            padding=8,
            relief="flat",
            background=BTN_BG,
            foreground=TEXT,
            borderwidth=0,
        )
        style.map(
            "TButton",
            background=[('active', BTN_ACTIVE)],
            foreground=[('disabled', SUB)]
        )

        # ------------------------
        # TOP BAR (estilo web)
        # ------------------------
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", side="top", padx=12, pady=14)

        # Barra superior con degradado (falsa usando Frame + Label)
        title_bar = tk.Frame(top, bg="#2d3436")
        title_bar.pack(fill="x", pady=(0,10))
        title_bar.configure(
            bg="black",
            highlightthickness=0,
        )

        tk.Label(
            title_bar,
            text="🥑 Sistema de Clasificación de Aguacate",
            fg="#00eaff",
            bg="black",
            font=FONT_TITLE,
            pady=6
        ).pack(anchor="w", padx=12)

        # LED estado
        state_frame = tk.Frame(top, bg=BG)
        state_frame.pack(side="left", pady=4)

        self.status_dot = tk.Canvas(state_frame, width=14, height=14, bg=BG, highlightthickness=0)
        self.status_dot.create_oval(
            2, 2, 12, 12, fill="#888", outline=""
        )
        self.status_dot.pack(side="left", padx=(10, 0))

        self.status_text = tk.Label(
            state_frame, text="Sin cámara", fg=SUB, bg=BG, font=FONT_SUB
        )
        self.status_text.pack(side="left", padx=6)

        # Expansor
        tk.Frame(top, bg=BG).pack(side="left", expand=True)

        # Panel de control
        ctl = tk.Frame(top, bg=BG)
        ctl.pack(side="right")

        tk.Label(ctl, text="Índice Cámara", fg=SUB, bg=BG, font=FONT_SUB)\
            .pack(side="left", padx=(0, 6))

        self.cam_var = tk.IntVar(value=1)
        self.cam_entry = tk.Entry(
            ctl, textvariable=self.cam_var, width=4,
            bg="#2d323d", fg=TEXT,
            insertbackground=TEXT, relief="flat"
        )
        self.cam_entry.pack(side="left")

        self.btn_start = ttk.Button(ctl, text="Iniciar", command=self.start_camera)
        self.btn_start.pack(side="left", padx=8)

        self.btn_stop = ttk.Button(ctl, text="Detener", command=self.stop_camera)
        self.btn_stop.pack(side="left")

        # ------------------------
        # CONTENIDO PRINCIPAL
        # ------------------------
        main = tk.Frame(root, bg=BG)
        main.pack(fill="both", expand=True, padx=12, pady=(6, 12))

        # ------------------------
        # PANEL IZQUIERDO (VIDEO)
        # ------------------------
        left = tk.Frame(main, bg=BG)
        left.pack(side="left", fill="both", expand=True)

        video_border = tk.Frame(
            left,
            bg=PANEL,
            highlightbackground="#3a3f4b",
            highlightthickness=2,
        )
        video_border.pack(fill="both", expand=True, padx=10, pady=10)
        video_border.pack_propagate(False)

        self.video_label = tk.Label(video_border, bg="#000000")
        self.video_label.place(relx=0.5, rely=0.5, anchor="center")

        # ------------------------
        # PANEL DERECHO
        # ------------------------
        right = tk.Frame(main, bg=BG, width=330)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        # ---------- TARJETA ↓ "Última detección" ----------
        card_current = tk.Frame(
            right,
            bg=PANEL,
            bd=0,
            highlightbackground="#3a3f4b",
            highlightthickness=2
        )
        card_current.pack(fill="x", padx=10, pady=(10, 8))

        tk.Label(
            card_current,
            text="Última detección",
            bg=PANEL, fg="#9ecbff",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 0))

        self.last_detect_lbl = tk.Label(
            card_current, text="—", bg=PANEL,
            fg=TEXT, font=FONT_VAL
        )
        self.last_detect_lbl.pack(anchor="w", padx=10, pady=(6, 14))

        # ---------- TARJETA ↓ Contadores ----------
        card_counts = tk.Frame(
            right,
            bg=PANEL,
            bd=0,
            highlightbackground="#3a3f4b",
            highlightthickness=2
        )
        card_counts.pack(fill="x", padx=10, pady=8)

        tk.Label(
            card_counts,
            text="Contadores",
            bg=PANEL, fg="#9ecbff",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=10, pady=(10, 0))

        counts_frame = tk.Frame(card_counts, bg=PANEL)
        counts_frame.pack(padx=10, pady=12, fill="x")

        self.c_sano = tk.Label(
            counts_frame, text="Sano\n0",
            bg=PANEL, fg=GREEN,
            font=("Segoe UI", 15, "bold"),
            justify="left"
        )
        self.c_sano.grid(row=0, column=0, sticky="w", pady=6)

        self.c_sarna = tk.Label(
            counts_frame, text="Sarna-negra\n0",
            bg=PANEL, fg=RED,
            font=("Segoe UI", 15, "bold"),
            justify="left"
        )
        self.c_sarna.grid(row=1, column=0, sticky="w", pady=6)

        self.c_antra = tk.Label(
            counts_frame, text="Antracnosis\n0",
            bg=PANEL, fg=YELLOW,
            font=("Segoe UI", 15, "bold"),
            justify="left"
        )
        self.c_antra.grid(row=2, column=0, sticky="w", pady=6)

        # STREAM
        self.stream = None
        self.update_video_loop()


    def start_camera(self):
        cam_index = self.cam_var.get()
        try:
            if self.stream:
                self.stream.stop()
            self.stream = CameraStream(cam_index)
            self.stream.start()
            self.status_dot.delete("all")
            self.status_dot.create_oval(2, 2, 12, 12, fill=OK, outline="")
            self.status_text.config(text=f"Cámara {cam_index} activa", fg=TEXT)
        except Exception as e:
            print("ERROR:", e)
            self.status_dot.delete("all")
            self.status_dot.create_oval(2, 2, 12, 12, fill="#6c6c6c", outline="")
            self.status_text.config(text="Error al abrir cámara", fg=SUB)

    def stop_camera(self):
        if self.stream:
            self.stream.stop()
            self.stream = None
        self.status_dot.delete("all")
        self.status_dot.create_oval(2, 2, 12, 12, fill="#6c6c6c", outline="")
        self.status_text.config(text="Sin cámara", fg=SUB)

    def update_video_loop(self):
        if self.stream and self.stream.frame is not None:
            frame = cv2.cvtColor(self.stream.frame, cv2.COLOR_BGR2RGB)
            frame = Image.fromarray(frame)

            max_w, max_h = 900, 620
            w, h = frame.size
            scale = min(max_w / w, max_h / h, 1.0)
            frame = frame.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

            img_tk = ImageTk.PhotoImage(frame)
            self.video_label.configure(image=img_tk)
            self.video_label.image = img_tk

            self.last_detect_lbl.config(text="Detectando...", fg=TEXT)

            # === NUEVO: actualizar labels de contadores ===
            if self.stream:
                self.c_sano.config(text=f"Sano\n{self.stream.counts['sano']}")
                self.c_sarna.config(text=f"Sarna-negra\n{self.stream.counts['sarna-negra']}")
                self.c_antra.config(text=f"Antracnosis\n{self.stream.counts['antracnosis']}")
        else:
            placeholder = Image.new("RGB", (960, 540), (30, 30, 30))
            img_tk = ImageTk.PhotoImage(placeholder)
            self.video_label.configure(image=img_tk)
            self.video_label.image = img_tk
            self.last_detect_lbl.config(text="Esperando cámara...", fg=SUB, font=("Segoe UI", 11))

        self.root.after(40, self.update_video_loop)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()