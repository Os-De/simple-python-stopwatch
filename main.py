# Stopwatch + Timer + Counter for Windows 11
# Run with: python main.py

import time
import math
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

try:
    import winsound
except Exception:  # pragma: no cover - non-windows
    winsound = None


BG = "#0b1220"
BG_ALT = "#121a2b"
CARD = "#0f172a"
FG = "#e2e8f0"
MUTED = "#94a3b8"
ACCENT = "#14b8a6"
ACCENT_2 = "#38bdf8"
WARN = "#f59e0b"
DANGER = "#ef4444"


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Pulse: Stopwatch + Timer + Counter")
        self.root.geometry("980x640")
        self.root.minsize(880, 560)

        self._running = True

        self._init_fonts()
        self._init_style()
        self._build_background()
        self._build_ui()
        self._bind_keys()

        # Stopwatch state
        self.sw_running = False
        self.sw_start_time = 0.0
        self.sw_elapsed = 0.0
        self.sw_after_id = None
        self.sw_laps = []

        # Timer state
        self.timer_running = False
        self.timer_after_id = None
        self.timer_total = 0.0
        self.timer_end_time = 0.0
        self.timer_remaining = 0.0

        # Counter state
        self.counter_value = 0

        self._update_stopwatch_display(0.0)
        self._update_timer_display(0.0)
        self._update_counter_display()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_close(self):
        self._running = False
        self.root.destroy()

    def _init_fonts(self):
        family_candidates = [
            "Segoe UI Variable Display",
            "Segoe UI Variable",
            "Segoe UI",
            "Tahoma",
        ]
        available = set(tkfont.families())
        for name in family_candidates:
            if name in available:
                self.font_family = name
                break
        else:
            self.font_family = "TkDefaultFont"

        self.font_title = tkfont.Font(family=self.font_family, size=24, weight="bold")
        self.font_subtitle = tkfont.Font(family=self.font_family, size=11)
        self.font_time = tkfont.Font(family=self.font_family, size=52, weight="bold")
        self.font_panel = tkfont.Font(family=self.font_family, size=13, weight="bold")
        self.font_mono = tkfont.Font(family="Consolas", size=11)

    def _init_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("App.TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD)
        style.configure("Header.TLabel", background=BG, foreground=FG, font=self.font_title)
        style.configure("Sub.TLabel", background=BG, foreground=MUTED, font=self.font_subtitle)
        style.configure("Panel.TLabel", background=CARD, foreground=FG, font=self.font_panel)
        style.configure("Time.TLabel", background=CARD, foreground=FG, font=self.font_time)
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=self.font_subtitle)
        style.configure("Mono.TLabel", background=CARD, foreground=FG, font=self.font_mono)
        style.configure("Card.TLabelframe", background=CARD, foreground=FG)
        style.configure("Card.TLabelframe.Label", background=CARD, foreground=MUTED, font=self.font_subtitle)

        style.configure(
            "Primary.TButton",
            background=ACCENT,
            foreground="#062d2a",
            font=self.font_panel,
            padding=(14, 10),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", "#18cdb7"), ("disabled", "#1c7b74")],
            foreground=[("disabled", "#0a2a27")],
        )

        style.configure(
            "Ghost.TButton",
            background=BG_ALT,
            foreground=FG,
            font=self.font_subtitle,
            padding=(12, 8),
            borderwidth=0,
        )
        style.map(
            "Ghost.TButton",
            background=[("active", "#1f2a44")],
        )

        style.configure(
            "Danger.TButton",
            background=DANGER,
            foreground="#2b0b0b",
            font=self.font_subtitle,
            padding=(12, 8),
            borderwidth=0,
        )
        style.map(
            "Danger.TButton",
            background=[("active", "#ff5c5c")],
        )

        style.configure(
            "Accent.TButton",
            background=ACCENT_2,
            foreground="#052233",
            font=self.font_subtitle,
            padding=(12, 8),
            borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#52ccff")],
        )

        style.configure("TNotebook", background=BG)
        style.configure("TNotebook.Tab", background=BG_ALT, foreground=FG, padding=(16, 8))
        style.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", FG)])
        style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=BG_ALT)

    def _build_background(self):
        self.canvas = tk.Canvas(self.root, highlightthickness=0)
        self.canvas.place(relwidth=1, relheight=1)
        self.root.bind("<Configure>", self._redraw_background)

    def _redraw_background(self, event=None):
        if not self._running:
            return
        self.canvas.delete("all")
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        if width <= 1 or height <= 1:
            return
        self._draw_gradient(self.canvas, width, height, BG, BG_ALT)
        self._draw_glow(self.canvas, width, height)

    def _draw_gradient(self, canvas, width, height, color1, color2):
        r1, g1, b1 = self._hex_to_rgb(color1)
        r2, g2, b2 = self._hex_to_rgb(color2)
        for i in range(height):
            ratio = i / max(height - 1, 1)
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            canvas.create_line(0, i, width, i, fill=color)

    def _draw_glow(self, canvas, width, height):
        canvas.create_oval(-120, -80, 380, 420, fill="#142036", outline="")
        canvas.create_oval(width - 420, height - 360, width + 200, height + 160, fill="#132438", outline="")
        canvas.create_oval(width - 220, -160, width + 160, 220, fill="#0c2440", outline="")

    def _hex_to_rgb(self, hex_color):
        hex_color = hex_color.strip("#")
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    def _build_ui(self):
        self.main = ttk.Frame(self.root, style="App.TFrame")
        self.main.place(relwidth=1, relheight=1)

        header = ttk.Frame(self.main, style="App.TFrame")
        header.pack(fill="x", padx=28, pady=(20, 10))

        title = ttk.Label(header, text="Pulse", style="Header.TLabel")
        title.grid(row=0, column=0, sticky="w")

        subtitle = ttk.Label(
            header,
            text="Stopwatch / Timer / Counter - stay sharp and on time",
            style="Sub.TLabel",
        )
        subtitle.grid(row=1, column=0, sticky="w")

        self.status = ttk.Label(header, text="Ready", style="Sub.TLabel")
        self.status.grid(row=0, column=1, rowspan=2, sticky="e")
        header.columnconfigure(1, weight=1)

        self.notebook = ttk.Notebook(self.main)
        self.notebook.pack(fill="both", expand=True, padx=24, pady=16)

        self.stopwatch_tab = ttk.Frame(self.notebook, style="App.TFrame")
        self.timer_tab = ttk.Frame(self.notebook, style="App.TFrame")
        self.counter_tab = ttk.Frame(self.notebook, style="App.TFrame")

        self.notebook.add(self.stopwatch_tab, text="Stopwatch")
        self.notebook.add(self.timer_tab, text="Timer")
        self.notebook.add(self.counter_tab, text="Counter")

        self._build_stopwatch_tab()
        self._build_timer_tab()
        self._build_counter_tab()

    def _build_stopwatch_tab(self):
        container = ttk.Frame(self.stopwatch_tab, style="App.TFrame")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        left = ttk.Frame(container, style="Card.TFrame")
        right = ttk.Frame(container, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Stopwatch", style="Panel.TLabel").pack(anchor="w", padx=16, pady=(16, 8))

        self.sw_indicator = tk.Canvas(left, width=16, height=16, highlightthickness=0, bg=CARD)
        self.sw_indicator.place(x=144, y=20)
        self.sw_indicator_dot = self.sw_indicator.create_oval(2, 2, 14, 14, fill="#1f2937", outline="")

        self.sw_time_label = ttk.Label(left, text="00:00.000", style="Time.TLabel")
        self.sw_time_label.pack(padx=16, pady=(12, 12))

        button_row = ttk.Frame(left, style="Card.TFrame")
        button_row.pack(padx=16, pady=(4, 16), fill="x")

        self.sw_start_btn = ttk.Button(button_row, text="Start", style="Primary.TButton", command=self.toggle_stopwatch)
        self.sw_start_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.sw_lap_btn = ttk.Button(button_row, text="Lap", style="Ghost.TButton", command=self.record_lap)
        self.sw_lap_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.sw_reset_btn = ttk.Button(button_row, text="Reset", style="Danger.TButton", command=self.reset_stopwatch)
        self.sw_reset_btn.pack(side="left", expand=True, fill="x")

        stats = ttk.Frame(left, style="Card.TFrame")
        stats.pack(padx=16, pady=(0, 18), fill="x")
        self.sw_lap_count = ttk.Label(stats, text="Laps: 0", style="Muted.TLabel")
        self.sw_lap_count.pack(side="left")
        self.sw_last_lap = ttk.Label(stats, text="Last lap: --", style="Muted.TLabel")
        self.sw_last_lap.pack(side="right")

        ttk.Label(right, text="Laps", style="Panel.TLabel").pack(anchor="w", padx=16, pady=(16, 8))

        self.lap_list = tk.Listbox(
            right,
            background=BG_ALT,
            foreground=FG,
            font=self.font_mono,
            selectbackground="#1f2937",
            highlightthickness=0,
            bd=0,
            activestyle="none",
        )
        self.lap_list.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def _build_timer_tab(self):
        container = ttk.Frame(self.timer_tab, style="App.TFrame")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        left = ttk.Frame(container, style="Card.TFrame")
        right = ttk.Frame(container, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Timer", style="Panel.TLabel").pack(anchor="w", padx=16, pady=(16, 8))

        self.timer_time_label = ttk.Label(left, text="00:00:00", style="Time.TLabel")
        self.timer_time_label.pack(padx=16, pady=(12, 12))

        self.timer_progress = ttk.Progressbar(left, mode="determinate", maximum=100)
        self.timer_progress.pack(fill="x", padx=18, pady=(0, 12))

        inputs = ttk.Frame(left, style="Card.TFrame")
        inputs.pack(padx=16, pady=(0, 8))

        self.timer_hours = tk.StringVar(value="0")
        self.timer_minutes = tk.StringVar(value="5")
        self.timer_seconds = tk.StringVar(value="0")

        self._timer_spinbox(inputs, "Hours", self.timer_hours, 0, 23, 0)
        self._timer_spinbox(inputs, "Minutes", self.timer_minutes, 0, 59, 1)
        self._timer_spinbox(inputs, "Seconds", self.timer_seconds, 0, 59, 2)

        button_row = ttk.Frame(left, style="Card.TFrame")
        button_row.pack(padx=16, pady=(4, 16), fill="x")

        self.timer_start_btn = ttk.Button(button_row, text="Start", style="Primary.TButton", command=self.toggle_timer)
        self.timer_start_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.timer_reset_btn = ttk.Button(button_row, text="Reset", style="Danger.TButton", command=self.reset_timer)
        self.timer_reset_btn.pack(side="left", expand=True, fill="x")

        ttk.Label(right, text="Quick Presets", style="Panel.TLabel").pack(anchor="w", padx=16, pady=(16, 8))

        presets = ttk.Frame(right, style="Card.TFrame")
        presets.pack(padx=16, pady=(0, 8), fill="x")

        for label, seconds in [("1 min", 60), ("5 min", 300), ("10 min", 600), ("25 min", 1500), ("45 min", 2700)]:
            btn = ttk.Button(presets, text=label, style="Ghost.TButton", command=lambda s=seconds: self.set_timer_preset(s))
            btn.pack(fill="x", pady=4)

        self.timer_status = ttk.Label(right, text="Load a preset or dial in your own.", style="Muted.TLabel")
        self.timer_status.pack(anchor="w", padx=16, pady=(10, 16))

    def _build_counter_tab(self):
        container = ttk.Frame(self.counter_tab, style="App.TFrame")
        container.pack(fill="both", expand=True, padx=16, pady=16)

        left = ttk.Frame(container, style="Card.TFrame")
        right = ttk.Frame(container, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="Counter", style="Panel.TLabel").pack(anchor="w", padx=16, pady=(16, 8))

        self.counter_label = ttk.Label(left, text="0", style="Time.TLabel")
        self.counter_label.pack(padx=16, pady=(12, 12))

        controls = ttk.Frame(left, style="Card.TFrame")
        controls.pack(padx=16, pady=(4, 16), fill="x")

        ttk.Button(controls, text="+1", style="Primary.TButton", command=lambda: self.bump_counter(1)).pack(
            side="left", expand=True, fill="x", padx=(0, 8)
        )
        ttk.Button(controls, text="-1", style="Danger.TButton", command=lambda: self.bump_counter(-1)).pack(
            side="left", expand=True, fill="x"
        )

        extras = ttk.Frame(left, style="Card.TFrame")
        extras.pack(padx=16, pady=(0, 16), fill="x")

        self.counter_step = tk.StringVar(value="5")
        ttk.Label(extras, text="Step", style="Muted.TLabel").pack(side="left")
        step_entry = ttk.Entry(extras, textvariable=self.counter_step, width=6, justify="center")
        step_entry.pack(side="left", padx=(8, 12))

        ttk.Button(extras, text="+Step", style="Accent.TButton", command=self.add_step).pack(
            side="left", expand=True, fill="x", padx=(0, 8)
        )
        ttk.Button(extras, text="Reset", style="Ghost.TButton", command=self.reset_counter).pack(
            side="left", expand=True, fill="x"
        )

        ttk.Label(right, text="Macros", style="Panel.TLabel").pack(anchor="w", padx=16, pady=(16, 8))

        macros = ttk.Frame(right, style="Card.TFrame")
        macros.pack(padx=16, pady=(0, 8), fill="x")

        for label, step in [("+5", 5), ("+10", 10), ("+25", 25), ("-5", -5)]:
            ttk.Button(macros, text=label, style="Ghost.TButton", command=lambda s=step: self.bump_counter(s)).pack(
                fill="x", pady=4
            )

        self.counter_status = ttk.Label(right, text="Track reps, tasks, or anything that counts.", style="Muted.TLabel")
        self.counter_status.pack(anchor="w", padx=16, pady=(10, 16))

    def _timer_spinbox(self, parent, label, var, frm, to, col):
        group = ttk.Frame(parent, style="Card.TFrame")
        group.grid(row=0, column=col, padx=8, pady=8)
        ttk.Label(group, text=label, style="Muted.TLabel").pack()
        spin = ttk.Spinbox(group, from_=frm, to=to, textvariable=var, width=4, justify="center")
        spin.pack(pady=4)

    def _bind_keys(self):
        self.root.bind("<space>", self._toggle_active)
        self.root.bind("r", self._reset_active)
        self.root.bind("l", self._lap_active)

    def _toggle_active(self, event=None):
        tab = self.notebook.index("current")
        if tab == 0:
            self.toggle_stopwatch()
        elif tab == 1:
            self.toggle_timer()
        else:
            self.add_step()

    def _reset_active(self, event=None):
        tab = self.notebook.index("current")
        if tab == 0:
            self.reset_stopwatch()
        elif tab == 1:
            self.reset_timer()
        else:
            self.reset_counter()

    def _lap_active(self, event=None):
        tab = self.notebook.index("current")
        if tab == 0:
            self.record_lap()

    def _format_stopwatch(self, seconds):
        total_ms = int(seconds * 1000)
        ms = total_ms % 1000
        total_seconds = total_ms // 1000
        s = total_seconds % 60
        total_minutes = total_seconds // 60
        m = total_minutes % 60
        h = total_minutes // 60
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"
        return f"{m:02d}:{s:02d}.{ms:03d}"

    def _format_timer(self, seconds):
        seconds = max(0, int(round(seconds)))
        s = seconds % 60
        m = (seconds // 60) % 60
        h = seconds // 3600
        return f"{h:02d}:{m:02d}:{s:02d}"

    def _update_stopwatch_display(self, elapsed):
        self.sw_time_label.config(text=self._format_stopwatch(elapsed))
        self.status.config(text="Stopwatch running" if self.sw_running else "Ready")
        if self.sw_running:
            pulse = int((math.sin(time.time() * 6) + 1) * 60)
            color = f"#{pulse:02x}{(120 + pulse // 2):02x}{(90 + pulse // 3):02x}"
            self.sw_indicator.itemconfig(self.sw_indicator_dot, fill=color)
        else:
            self.sw_indicator.itemconfig(self.sw_indicator_dot, fill="#1f2937")

    def toggle_stopwatch(self):
        if not self.sw_running:
            self.sw_running = True
            self.sw_start_time = time.perf_counter() - self.sw_elapsed
            self.sw_start_btn.config(text="Pause")
            self._tick_stopwatch()
        else:
            self.sw_running = False
            self.sw_elapsed = time.perf_counter() - self.sw_start_time
            self.sw_start_btn.config(text="Start")
            self._update_stopwatch_display(self.sw_elapsed)

    def _tick_stopwatch(self):
        if not self.sw_running:
            return
        now = time.perf_counter()
        self.sw_elapsed = now - self.sw_start_time
        self._update_stopwatch_display(self.sw_elapsed)
        self.sw_after_id = self.root.after(20, self._tick_stopwatch)

    def reset_stopwatch(self):
        self.sw_running = False
        self.sw_elapsed = 0.0
        self.sw_start_btn.config(text="Start")
        self.lap_list.delete(0, tk.END)
        self.sw_laps.clear()
        self.sw_lap_count.config(text="Laps: 0")
        self.sw_last_lap.config(text="Last lap: --")
        self._update_stopwatch_display(0.0)

    def record_lap(self):
        if not self.sw_running:
            return
        elapsed = self.sw_elapsed
        split = elapsed - (self.sw_laps[-1][1] if self.sw_laps else 0.0)
        lap_number = len(self.sw_laps) + 1
        self.sw_laps.append((elapsed, elapsed))
        lap_text = f"Lap {lap_number:02d}  +{self._format_stopwatch(split)}   {self._format_stopwatch(elapsed)}"
        self.lap_list.insert(0, lap_text)
        self.sw_lap_count.config(text=f"Laps: {lap_number}")
        self.sw_last_lap.config(text=f"Last lap: {self._format_stopwatch(split)}")

    def _update_timer_display(self, remaining):
        self.timer_time_label.config(text=self._format_timer(remaining))
        if self.timer_total > 0:
            progress = max(0.0, min(1.0, (self.timer_total - remaining) / self.timer_total))
            self.timer_progress["value"] = progress * 100
        else:
            self.timer_progress["value"] = 0

    def _get_timer_input_seconds(self):
        try:
            hours = int(self.timer_hours.get())
            minutes = int(self.timer_minutes.get())
            seconds = int(self.timer_seconds.get())
        except ValueError:
            return 0
        return max(0, hours * 3600 + minutes * 60 + seconds)

    def set_timer_preset(self, seconds):
        self.timer_hours.set(str(seconds // 3600))
        self.timer_minutes.set(str((seconds % 3600) // 60))
        self.timer_seconds.set(str(seconds % 60))
        self.timer_status.config(text=f"Preset loaded: {self._format_timer(seconds)}")
        if not self.timer_running:
            self.timer_total = seconds
            self.timer_remaining = seconds
            self._update_timer_display(seconds)

    def toggle_timer(self):
        if not self.timer_running:
            if self.timer_remaining <= 0:
                self.timer_total = self._get_timer_input_seconds()
                self.timer_remaining = self.timer_total
            if self.timer_total <= 0:
                self.timer_status.config(text="Set a duration first.")
                return
            self.timer_running = True
            self.timer_end_time = time.perf_counter() + self.timer_remaining
            self.timer_start_btn.config(text="Pause")
            self.timer_status.config(text="Timer running")
            self._tick_timer()
        else:
            self.timer_running = False
            self.timer_remaining = max(0.0, self.timer_end_time - time.perf_counter())
            self.timer_start_btn.config(text="Start")
            self.timer_status.config(text="Paused")
            self._update_timer_display(self.timer_remaining)

    def _tick_timer(self):
        if not self.timer_running:
            return
        remaining = self.timer_end_time - time.perf_counter()
        if remaining <= 0:
            self.timer_running = False
            self.timer_remaining = 0
            self.timer_start_btn.config(text="Start")
            self._update_timer_display(0)
            self.timer_status.config(text="Time's up.")
            self._alert_done()
            return
        self.timer_remaining = remaining
        self._update_timer_display(remaining)
        self.timer_after_id = self.root.after(100, self._tick_timer)

    def reset_timer(self):
        self.timer_running = False
        self.timer_total = 0
        self.timer_remaining = 0
        self.timer_start_btn.config(text="Start")
        self.timer_status.config(text="Reset. Dial a duration.")
        self._update_timer_display(0)

    def _alert_done(self):
        if winsound:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        self.root.bell()

    def _update_counter_display(self):
        self.counter_label.config(text=str(self.counter_value))
        if self.counter_value == 0:
            self.counter_status.config(text="Ready for a new run.")
        else:
            self.counter_status.config(text=f"Total: {self.counter_value}")

    def bump_counter(self, amount):
        self.counter_value += int(amount)
        self._update_counter_display()

    def add_step(self):
        try:
            step = int(self.counter_step.get())
        except ValueError:
            step = 1
            self.counter_step.set("1")
        self.bump_counter(step)

    def reset_counter(self):
        self.counter_value = 0
        self._update_counter_display()


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
