import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random

from comparison import show_comparison
from simulator import run_simulation


# =====================================
# THEME
# =====================================

BG = "#101827"
PANEL = "#1B2638"
PANEL_LIGHT = "#243249"
ACCENT = "#3B82F6"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
SUCCESS = "#22C55E"
DANGER = "#EF4444"
HIT_BG = "#14532D"
REPLACED_BG = "#7F1D1D"
LOADED_BG = "#1E3A8A"
ROW_ALT = "#172033"

HOVER_COLORS = {
    ACCENT: "#60A5FA",
    PANEL_LIGHT: "#334155",
    DANGER: "#F87171"
}


ALGORITHMS = ["FIFO", "LRU", "OPTIMAL"]

ALGORITHM_INFO = {
    "FIFO": (
        "First-In, First-Out",
        "Replaces the page that entered memory first."
    ),
    "LRU": (
        "Least Recently Used",
        "Replaces the page that has not been used for the longest time."
    ),
    "OPTIMAL": (
        "Optimal Page Replacement",
        "Replaces the page that will not be used for the longest time "
        "in the future."
    )
}


# =====================================
# MAIN APPLICATION
# =====================================

class FrameFlowApp:

    def __init__(self, root):

        self.root = root
        self.root.title("FrameFlow - Page Replacement Simulator")
        self.root.geometry("1180x960")
        self.root.minsize(980, 720)
        self.root.configure(bg=BG)

        self.result = None
        self.current_step = 0
        self.frame_slots = []
        self.frame_slot_frames = []
        self.frame_slot_headers = []
        self.autoplay_running = False
        self.autoplay_job = None
        self._scrubber_guard = 0

        self.create_styles()
        self.create_main_layout()

        self.root.bind("<Right>", self.handle_shortcut)
        self.root.bind("<Left>", self.handle_shortcut)
        self.root.bind("a", self.handle_shortcut)
        self.root.bind("r", self.handle_shortcut)

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    # =====================================
    # STYLES
    # =====================================

    def create_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            rowheight=32,
            font=("Segoe UI", 9),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background=PANEL_LIGHT,
            foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )

        style.map(
            "Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", TEXT)]
        )

        style.configure(
            "TCombobox",
            fieldbackground=PANEL_LIGHT,
            background=PANEL_LIGHT,
            foreground=TEXT,
            arrowcolor=TEXT
        )

        style.map(
            "TCombobox",
            fieldbackground=[("readonly", PANEL_LIGHT)],
            foreground=[("readonly", TEXT)]
        )

        for orientation in ("Vertical", "Horizontal"):
            style.configure(
                f"Dark.{orientation}.TScrollbar",
                background=PANEL_LIGHT,
                troughcolor=PANEL,
                arrowcolor=TEXT,
                bordercolor=PANEL,
                darkcolor=PANEL_LIGHT,
                lightcolor=PANEL_LIGHT
            )


    # =====================================
    # MAIN LAYOUT - SCROLLABLE
    # =====================================

    def create_main_layout(self):

        # Container for the canvas and scrollbar
        container = tk.Frame(self.root, bg=BG)
        container.pack(fill="both", expand=True)

        # Scrollable canvas
        self.main_canvas = tk.Canvas(
            container,
            bg=BG,
            highlightthickness=0
        )

        self.main_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Vertical scrollbar
        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.main_canvas.yview,
            style="Dark.Vertical.TScrollbar"
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.main_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        # Main content inside the canvas
        self.scrollable_frame = tk.Frame(
            self.main_canvas,
            bg=BG
        )

        self.canvas_window = self.main_canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        # Update scroll area when content changes
        self.scrollable_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        # Make content fit the canvas width
        self.main_canvas.bind(
            "<Configure>",
            self.resize_scrollable_frame
        )

        # Wheel events are delivered to the widget under the pointer, not to
        # the canvas parent, so bind globally and route the event ourselves.
        # The trace table and other windows keep their native behaviour.
        self.root.bind_all("<MouseWheel>", self.on_mousewheel)
        self.root.bind_all("<Button-4>", self.on_mousewheel)
        self.root.bind_all("<Button-5>", self.on_mousewheel)

        # DASHBOARD: controls on the left, trace on the right.
        main = tk.Frame(
            self.scrollable_frame,
            bg=BG
        )

        main.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=16
        )

        main.columnconfigure(0, weight=0, minsize=360)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(1, weight=1)

        # HEADER
        header = tk.Frame(main, bg=BG)
        header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 14)
        )

        title_box = tk.Frame(header, bg=BG)
        title_box.pack(side="left")

        tk.Label(
            title_box,
            text="FRAMEFLOW",
            font=("Segoe UI", 25, "bold"),
            fg=TEXT,
            bg=BG
        ).pack(anchor="w")

        tk.Label(
            title_box,
            text="PAGE REPLACEMENT ALGORITHM SIMULATOR",
            font=("Segoe UI", 9, "bold"),
            fg=ACCENT,
            bg=BG
        ).pack(anchor="w")

        self.header_badge = tk.Label(
            header,
            text="FIFO  •  3 FRAMES  •  12 REFS",
            font=("Segoe UI", 9, "bold"),
            fg=TEXT,
            bg=PANEL_LIGHT,
            padx=14,
            pady=8
        )
        self.header_badge.pack(side="right")

        left_column = tk.Frame(main, bg=BG)
        left_column.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(0, 14)
        )

        right_column = tk.Frame(main, bg=BG)
        right_column.grid(row=1, column=1, sticky="nsew")

        # INPUT PANEL
        self.create_input_panel(left_column)

        # STATISTICS
        self.create_statistics_panel(left_column)

        # MEMORY VISUALIZATION
        self.create_memory_panel(left_column)

        # PLAYBACK CONTROLS
        self.create_playback_panel(left_column)

        # TRACE TABLE
        self.create_trace_panel(right_column)

    # =====================================
    # SCROLLING HELPERS
    # =====================================

    def update_scroll_region(self, event=None):

        self.main_canvas.configure(
            scrollregion=self.main_canvas.bbox("all")
        )

    def resize_scrollable_frame(self, event):

        self.main_canvas.itemconfig(
            self.canvas_window,
            width=event.width
        )

    def on_mousewheel(self, event):

        if not self._scroll_main_canvas(event.widget):
            return

        delta = getattr(event, "delta", 0)

        if delta:
            amount = -1 if delta > 0 else 1
        else:
            amount = -1 if getattr(event, "num", 0) == 4 else 1

        self.main_canvas.yview_scroll(amount, "units")

    def _scroll_main_canvas(self, widget):

        if widget is None:
            return False

        # Let the trace table and scrollbars handle their own wheel events.
        if isinstance(widget, (ttk.Treeview, ttk.Scrollbar)):
            return False

        canvas_path = str(self.main_canvas)
        widget_path = str(widget)

        return (
            widget_path == canvas_path
            or widget_path.startswith(canvas_path + ".")
        )

    # =====================================
    # INPUT PANEL
    # =====================================

    def create_input_panel(self, parent):

        panel = tk.Frame(parent, bg=PANEL)
        panel.pack(fill="x", pady=(0, 12))

        header = tk.Frame(panel, bg=PANEL)
        header.pack(fill="x", padx=14, pady=(9, 6))

        tk.Label(
            header,
            text="SIMULATION SETTINGS",
            font=("Segoe UI", 11, "bold"),
            fg=TEXT,
            bg=PANEL
        ).pack(side="left")

        tk.Label(
            header,
            text="↵ to run",
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=PANEL
        ).pack(side="right")

        fields = tk.Frame(panel, bg=PANEL)
        fields.pack(fill="x", padx=14, pady=(0, 8))
        fields.columnconfigure(0, weight=1)
        fields.columnconfigure(1, weight=1)

        # PAGE REFERENCES

        tk.Label(
            fields,
            text="PAGE REFERENCES",
            font=("Segoe UI", 8, "bold"),
            fg=MUTED,
            bg=PANEL
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        self.page_entry = tk.Entry(
            fields,
            font=("Segoe UI", 11),
            bg=PANEL_LIGHT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat"
        )

        self.page_entry.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            ipady=5,
            pady=(4, 0)
        )

        self.page_entry.insert(
            0,
            "1 2 3 1 4 5 2 1 2 3 4 5"
        )

        self.page_entry.bind(
            "<Return>",
            lambda event: self.run_simulation()
        )
        self.page_entry.bind(
            "<KeyRelease>",
            lambda event: self.update_header_badge()
        )

        # FRAME COUNT AND ALGORITHM

        frame_frame = tk.Frame(fields, bg=PANEL)
        frame_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(8, 0)
        )

        tk.Label(
            frame_frame,
            text="FRAME COUNT",
            font=("Segoe UI", 8, "bold"),
            fg=MUTED,
            bg=PANEL
        ).grid(row=0, column=0, sticky="w")

        self.frame_entry = tk.Entry(
            frame_frame,
            width=8,
            font=("Segoe UI", 11),
            bg=PANEL_LIGHT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat"
        )

        self.frame_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            ipady=5,
            pady=(4, 0)
        )

        self.frame_entry.insert(0, "3")

        self.frame_entry.bind(
            "<Return>",
            lambda event: self.run_simulation()
        )
        self.frame_entry.bind(
            "<KeyRelease>",
            lambda event: self.update_header_badge()
        )

        algorithm_frame = tk.Frame(fields, bg=PANEL)
        algorithm_frame.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(10, 0),
            pady=(8, 0)
        )

        tk.Label(
            algorithm_frame,
            text="ALGORITHM",
            font=("Segoe UI", 8, "bold"),
            fg=MUTED,
            bg=PANEL
        ).grid(row=0, column=0, sticky="w")

        self.algorithm_var = tk.StringVar(value="FIFO")

        self.algorithm_dropdown = ttk.Combobox(
            algorithm_frame,
            textvariable=self.algorithm_var,
            values=ALGORITHMS,
            state="readonly",
            width=10,
            font=("Segoe UI", 10)
        )

        self.algorithm_dropdown.grid(
            row=1,
            column=0,
            sticky="ew",
            ipady=4,
            pady=(5, 0)
        )

        self.algorithm_dropdown.bind(
            "<<ComboboxSelected>>",
            self.update_algorithm_info
        )

        # ACTION BUTTONS

        button_frame = tk.Frame(fields, bg=PANEL)
        button_frame.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(9, 0)
        )
        for column in range(3):
            button_frame.columnconfigure(column, weight=1)

        self.run_button = self.create_control_button(
            button_frame,
            "RUN",
            self.run_simulation,
            ACCENT
        )
        self.run_button.config(padx=5, pady=6)
        self.run_button.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        self.compare_button = self.create_control_button(
            button_frame,
            "COMPARE",
            self.compare_algorithms,
            PANEL_LIGHT
        )
        self.compare_button.config(padx=5, pady=6)
        self.compare_button.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(4, 0)
        )

        self.random_button = self.create_control_button(
            button_frame,
            "RANDOM",
            self.open_random_generator,
            PANEL_LIGHT
        )
        self.random_button.config(padx=5, pady=6)
        self.random_button.grid(
            row=0,
            column=2,
            sticky="ew",
            padx=(4, 0)
        )

        # ALGORITHM DESCRIPTION

        self.algorithm_description = tk.Label(
            panel,
            text=ALGORITHM_INFO["FIFO"][1],
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=PANEL,
            wraplength=340,
            justify="left"
        )

        self.algorithm_description.pack(
            anchor="w",
            padx=14,
            pady=(0, 8)
        )

    # =====================================
    # BUTTON HELPER
    # =====================================

    def create_control_button(
        self,
        parent,
        text,
        command,
        color
    ):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9, "bold"),
            bg=color,
            fg=TEXT,
            activebackground=ACCENT,
            activeforeground=TEXT,
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=9
        )

        def on_enter(event):
            button.hover_previous = button.cget("bg")
            button.config(bg=HOVER_COLORS.get(button.hover_previous, color))

        def on_leave(event):
            button.config(bg=getattr(button, "hover_previous", color))

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

        return button

    # =====================================
    # ALGORITHM DESCRIPTION
    # =====================================

    def update_algorithm_info(self, event=None):

        algorithm = self.algorithm_var.get()

        _, description = ALGORITHM_INFO[algorithm]

        self.algorithm_description.config(text=description)

        self.update_header_badge(algorithm)

    def update_header_badge(self, algorithm=None):

        algorithm = algorithm or self.algorithm_var.get()

        if self.result:
            frames = self.result["frame_count"]
            references = self.result["total_references"]
        else:
            frames = self.frame_entry.get().strip() or "?"
            references = len(self.page_entry.get().split())

        self.header_badge.config(
            text=(
                f"{algorithm}  •  {frames} FRAMES  •  "
                f"{references} REFS"
            )
        )

    # =====================================
    # STATISTICS PANEL
    # =====================================

    def create_statistics_panel(self, parent):

        container = tk.Frame(parent, bg=BG)
        container.pack(fill="x", pady=(0, 12))
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)

        self.stat_values = {}

        stats = [
            ("HITS", "0", SUCCESS),
            ("PAGE FAULTS", "0", DANGER),
            ("HIT RATE", "0.00%", ACCENT),
            ("FAULT RATE", "0.00%", DANGER)
        ]

        for index, (title, value, color) in enumerate(stats):

            card = tk.Frame(
                container,
                bg=PANEL,
                padx=13,
                pady=4
            )

            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="ew",
                padx=(0, 8),
                pady=(0, 8)
            )

            tk.Label(
                card,
                text=title,
                font=("Segoe UI", 7, "bold"),
                fg=MUTED,
                bg=PANEL
            ).pack(anchor="w")

            value_label = tk.Label(
                card,
                text=value,
                font=("Segoe UI", 16, "bold"),
                fg=color,
                bg=PANEL
            )

            value_label.pack(anchor="w")

            self.stat_values[title] = value_label

    # =====================================
    # MEMORY VISUALIZATION
    # =====================================

    def create_memory_panel(self, parent):

        self.memory_panel = tk.Frame(
            parent,
            bg=PANEL,
            padx=18,
            pady=10
        )

        self.memory_panel.pack(
            fill="x",
            pady=(0, 12)
        )

        tk.Label(
            self.memory_panel,
            text="PHYSICAL MEMORY",
            font=("Segoe UI", 11, "bold"),
            fg=TEXT,
            bg=PANEL
        ).pack(anchor="w")

        summary_row = tk.Frame(self.memory_panel, bg=PANEL)
        summary_row.pack(fill="x", pady=(6, 3))

        self.current_page_label = tk.Label(
            summary_row,
            text="Current Page: -",
            font=("Segoe UI", 10),
            fg=MUTED,
            bg=PANEL
        )
        self.current_page_label.pack(side="left")

        self.final_frames_label = tk.Label(
            summary_row,
            text="Final Frames: -",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=PANEL
        )
        self.final_frames_label.pack(side="right")

        self.memory_slots_container = tk.Frame(
            self.memory_panel,
            bg=PANEL
        )

        self.memory_slots_container.pack(
            fill="x",
            pady=3
        )

        self.status_label = tk.Label(
            self.memory_panel,
            text="Run a simulation to begin.",
            font=("Segoe UI", 10, "bold"),
            fg=MUTED,
            bg=PANEL,
            wraplength=340,
            justify="left"
        )

        self.status_label.pack(
            anchor="w",
            pady=(5, 0)
        )

        legend = tk.Frame(self.memory_panel, bg=PANEL)
        legend.pack(anchor="w", pady=(5, 0))

        for text, color in (
            ("HIT", SUCCESS),
            ("REPLACED", DANGER),
            ("LOADED", ACCENT)
        ):
            tk.Label(
                legend,
                text=text,
                font=("Segoe UI", 8, "bold"),
                fg=color,
                bg=PANEL
            ).pack(side="left", padx=(0, 12))

    def build_memory_slots(self, frame_count):

        for widget in self.memory_slots_container.winfo_children():
            widget.destroy()

        self.frame_slots = []
        self.frame_slot_frames = []
        self.frame_slot_headers = []

        columns = min(frame_count, 4) if frame_count else 1
        font_size = 16 if frame_count <= 6 else 13 if frame_count <= 12 else 11

        for column in range(columns):
            self.memory_slots_container.columnconfigure(column, weight=1)

        for index in range(frame_count):

            slot = tk.Frame(
                self.memory_slots_container,
                bg=PANEL_LIGHT,
                padx=12,
                pady=7
            )

            slot.grid(
                row=index // columns,
                column=index % columns,
                sticky="ew",
                padx=4,
                pady=4
            )

            header_label = tk.Label(
                slot,
                text=f"FRAME {index + 1}",
                font=("Segoe UI", 8, "bold"),
                fg=MUTED,
                bg=PANEL_LIGHT
            )
            header_label.pack()

            value_label = tk.Label(
                slot,
                text="-",
                font=("Segoe UI", font_size, "bold"),
                fg=TEXT,
                bg=PANEL_LIGHT
            )

            value_label.pack(pady=(5, 0))

            self.frame_slots.append(value_label)
            self.frame_slot_frames.append(slot)
            self.frame_slot_headers.append(header_label)

    def update_memory_display(
        self,
        frames,
        page=None,
        status=None,
        replaced=None,
        replaced_index=None
    ):

        hit_index = None
        fault_index = None

        if status == "HIT" and page in frames:
            hit_index = frames.index(page)

        elif status == "FAULT":
            if (
                replaced_index is not None
                and 0 <= replaced_index < len(frames)
            ):
                fault_index = replaced_index
            elif page in frames:
                fault_index = frames.index(page)

        for index, label in enumerate(self.frame_slots):

            if index < len(frames):
                label.config(text=str(frames[index]))
            else:
                label.config(text="-")

            background = PANEL_LIGHT

            if index == hit_index:
                background = HIT_BG
            elif index == fault_index:
                background = (
                    REPLACED_BG if replaced is not None else LOADED_BG
                )

            label.config(bg=background)
            self.frame_slot_frames[index].config(bg=background)
            self.frame_slot_headers[index].config(bg=background)

    # =====================================
    # PLAYBACK PANEL
    # =====================================

    def create_playback_panel(self, parent):

        panel = tk.Frame(parent, bg=PANEL)
        panel.pack(fill="x", pady=(0, 12))

        tk.Label(
            panel,
            text="SIMULATION PLAYBACK",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT,
            bg=PANEL
        ).pack(anchor="w", padx=14, pady=(8, 5))

        controls = tk.Frame(panel, bg=PANEL)
        controls.pack(fill="x", padx=14, pady=(0, 6))

        for column in range(4):
            controls.columnconfigure(column, weight=1)

        self.previous_button = self.create_control_button(
            controls,
            "PREVIOUS",
            self.previous_step,
            PANEL_LIGHT
        )
        self.previous_button.grid(
            row=0, column=0, sticky="ew", padx=(0, 3)
        )

        self.reset_button = self.create_control_button(
            controls,
            "RESET",
            self.reset_playback,
            PANEL_LIGHT
        )
        self.reset_button.grid(
            row=0, column=1, sticky="ew", padx=3
        )

        self.autoplay_button = self.create_control_button(
            controls,
            "AUTO PLAY",
            self.toggle_autoplay,
            ACCENT
        )
        self.autoplay_button.grid(
            row=0, column=2, sticky="ew", padx=3
        )

        self.next_button = self.create_control_button(
            controls,
            "NEXT",
            self.next_step,
            PANEL_LIGHT
        )
        self.next_button.grid(
            row=0, column=3, sticky="ew", padx=(3, 0)
        )

        for button in (
            self.previous_button,
            self.reset_button,
            self.autoplay_button,
            self.next_button
        ):
            button.config(padx=5, pady=5)

        self.progress_label = tk.Label(
            controls,
            text="Step 0 / 0",
            font=("Segoe UI", 9, "bold"),
            fg=MUTED,
            bg=PANEL
        )
        self.progress_label.grid(
            row=1, column=0, columnspan=4, sticky="w", pady=(5, 0)
        )

        self.scrubber = tk.Scale(
            controls,
            from_=0,
            to=0,
            orient="horizontal",
            command=self.on_scrub,
            showvalue=False,
            bg=PANEL,
            fg=TEXT,
            troughcolor=PANEL_LIGHT,
            activebackground=ACCENT,
            highlightthickness=0,
            length=220
        )
        self.scrubber.grid(
            row=2,
            column=0,
            columnspan=4,
            sticky="ew",
            pady=(5, 0)
        )

        tk.Label(
            controls,
            text="←/→ step   ·   A autoplay   ·   R reset",
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=PANEL
        ).grid(
            row=3, column=0, columnspan=4, sticky="w", pady=(3, 0)
        )

    def on_scrub(self, value):

        if not self.result or self._scrubber_guard:
            return

        self.stop_autoplay()
        self.current_step = int(value)
        self.show_step()

    def _release_scrubber_guard(self):

        if self._scrubber_guard > 0:
            self._scrubber_guard -= 1

    def handle_shortcut(self, event):

        if event.widget.winfo_class() in (
            "Entry", "TEntry", "TCombobox", "Checkbutton", "TCheckbutton"
        ):
            return

        key = event.keysym

        if key == "Right":
            self.next_step()
        elif key == "Left":
            self.previous_step()
        elif key.lower() == "a":
            self.toggle_autoplay()
        elif key.lower() == "r":
            self.reset_playback()

    # =====================================
    # TRACE TABLE
    # =====================================

    def create_trace_panel(self, parent):

        panel = tk.Frame(parent, bg=PANEL)
        panel.pack(fill="both", expand=True)

        header = tk.Frame(panel, bg=PANEL)
        header.pack(fill="x", padx=15, pady=(12, 8))

        tk.Label(
            header,
            text="SIMULATION TRACE",
            font=("Segoe UI", 11, "bold"),
            fg=TEXT,
            bg=PANEL
        ).pack(side="left")

        export_button = self.create_control_button(
            header,
            "EXPORT CSV",
            self.export_trace,
            PANEL_LIGHT
        )
        export_button.config(padx=8, pady=5)
        export_button.pack(side="right")

        table_container = tk.Frame(panel, bg=PANEL)
        table_container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.trace_table = ttk.Treeview(
            table_container,
            show="headings",
            height=16
        )

        vertical_scroll = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.trace_table.yview,
            style="Dark.Vertical.TScrollbar"
        )

        horizontal_scroll = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=self.trace_table.xview,
            style="Dark.Horizontal.TScrollbar"
        )

        self.trace_table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.trace_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        vertical_scroll.pack(
            side="right",
            fill="y"
        )

        horizontal_scroll.pack(
            side="bottom",
            fill="x"
        )

        self.trace_table.tag_configure("HIT", foreground=SUCCESS)
        self.trace_table.tag_configure("FAULT", foreground=DANGER)
        self.trace_table.tag_configure("ODD", background=ROW_ALT)

    def export_trace(self):

        if not self.result:
            messagebox.showinfo(
                "No Simulation",
                "Run a simulation before exporting the trace.",
                parent=self.root
            )
            return

        path = filedialog.asksaveasfilename(
            parent=self.root,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=(
                f"frameflow_{self.result['algorithm'].lower()}.csv"
            )
        )

        if not path:
            return

        import csv

        columns = self.trace_table["columns"]

        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(columns)

            for row in self.trace_table.get_children():
                writer.writerow(self.trace_table.item(row, "values"))

        messagebox.showinfo(
            "Trace Exported",
            f"Saved to:\n{path}",
            parent=self.root
        )

    # =====================================
    # INPUT VALIDATION
    # =====================================

    def get_user_input(self):

        page_input = self.page_entry.get().strip()

        if not page_input:
            raise ValueError(
                "Page reference string cannot be empty."
            )

        try:
            reference_string = list(
                map(int, page_input.split())
            )
        except ValueError:
            raise ValueError(
                "Page references must be integers separated by spaces."
            )

        if any(page < 0 for page in reference_string):
            raise ValueError(
                "Page references cannot be negative."
            )

        frame_input = self.frame_entry.get().strip()

        try:
            frame_count = int(frame_input)
        except ValueError:
            raise ValueError(
                "Frame count must be a valid integer."
            )

        if frame_count <= 0:
            raise ValueError(
                "Frame count must be greater than zero."
            )

        # Keep the physical-memory boxes readable on screen.
        if frame_count > 20:
            raise ValueError(
                "Frame count cannot exceed 20."
            )

        return reference_string, frame_count

    # =====================================
    # RUN SIMULATION
    # =====================================

    def clear_results(self, message="Run a simulation to begin."):

        self.stop_autoplay()

        self.result = None
        self.current_step = 0

        self.trace_table.delete(*self.trace_table.get_children())
        self.update_memory_display([])

        for title, value in (
            ("HITS", "0"),
            ("PAGE FAULTS", "0"),
            ("HIT RATE", "0.00%"),
            ("FAULT RATE", "0.00%")
        ):
            self.stat_values[title].config(text=value)

        self.current_page_label.config(text="Current Page: -")
        self.final_frames_label.config(text="Final Frames: -")
        self.status_label.config(text=message, fg=MUTED)
        self.progress_label.config(text="Step 0 / 0")
        self.scrubber.config(to=0)
        self.scrubber.set(0)
        self.update_header_badge()

    def run_simulation(self):

        self.stop_autoplay()

        try:

            reference_string, frame_count = self.get_user_input()

            algorithm = self.algorithm_var.get()

            self.result = run_simulation(
                reference_string,
                frame_count,
                algorithm
            )

            self.current_step = 0

            self.build_memory_slots(frame_count)
            self.update_statistics()
            self.build_trace_table()

            self.final_frames_label.config(
                text=f"Final Frames: {self.result['final_frames']}"
            )

            self.scrubber.config(to=len(self.result["trace"]))
            self.update_header_badge(algorithm)
            self.reset_playback()

        except ValueError as error:
            self.clear_results("Invalid input. Previous results cleared.")
            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except Exception as error:
            self.clear_results("Simulation failed. Previous results cleared.")
            messagebox.showerror(
                "Simulation Error",
                str(error)
            )

    # =====================================
    # UPDATE STATISTICS
    # =====================================

    def update_statistics(self):

        if not self.result:
            return

        hits = self.result["hits"]
        faults = self.result["faults"]
        total = self.result["total_references"]

        hit_rate = hits / total * 100
        fault_rate = faults / total * 100

        self.stat_values["HITS"].config(
            text=str(hits)
        )

        self.stat_values["PAGE FAULTS"].config(
            text=str(faults)
        )

        self.stat_values["HIT RATE"].config(
            text=f"{hit_rate:.2f}%"
        )

        self.stat_values["FAULT RATE"].config(
            text=f"{fault_rate:.2f}%"
        )

    # =====================================
    # BUILD TRACE TABLE
    # =====================================

    def build_trace_table(self):

        self.trace_table.delete(
            *self.trace_table.get_children()
        )

        if not self.result:
            return

        # The first trace row may contain fewer frames than requested,
        # so use the frame count recorded with the result.
        frame_count = self.result["frame_count"]

        columns = [
            "Step",
            "Page"
        ]

        for index in range(frame_count):
            columns.append(f"Frame {index + 1}")

        columns.extend([
            "Replaced",
            "Status"
        ])

        self.trace_table["columns"] = columns

        for column in columns:

            self.trace_table.heading(
                column,
                text=column.upper()
            )

            self.trace_table.column(
                column,
                width=95,
                anchor="center"
            )

        for row_index, item in enumerate(self.result["trace"]):

            values = [
                item["step"],
                item["page"]
            ]

            for index in range(frame_count):

                if index < len(item["frames"]):
                    values.append(item["frames"][index])
                else:
                    values.append("-")

            replaced = item["replaced"]

            if replaced is None:
                replaced = "-"

            values.extend([
                replaced,
                item["status"]
            ])

            tags = [item["status"]]

            if row_index % 2:
                tags.append("ODD")

            self.trace_table.insert(
                "",
                "end",
                values=values,
                tags=tuple(tags)
            )

    # =====================================
    # PLAYBACK
    # =====================================

    def show_step(self):

        if not self.result:
            return

        trace = self.result["trace"]
        total_steps = len(trace)

        self.progress_label.config(
            text=f"Step {self.current_step} / {total_steps}"
        )

        # Scale.set() can dispatch the scrubber command on a later update.
        # Guard it so playback updates do not look like a user scrub and stop
        # autoplay.
        self._scrubber_guard += 1
        self.scrubber.set(self.current_step)
        self.root.after_idle(self._release_scrubber_guard)

        if self.current_step == 0:

            self.current_page_label.config(
                text="Current Page: -"
            )

            self.update_memory_display([])

            self.status_label.config(
                text="Ready to begin simulation.",
                fg=MUTED
            )

            self.trace_table.selection_remove(
                self.trace_table.selection()
            )

            return

        item = trace[self.current_step - 1]

        self.current_page_label.config(
            text=f"Current Page: {item['page']}"
        )

        self.update_memory_display(
            item["frames"],
            page=item["page"],
            status=item["status"],
            replaced=item["replaced"],
            replaced_index=item.get("replaced_index")
        )

        if item["status"] == "HIT":

            message = "HIT — Page already exists in memory."
            color = SUCCESS

        else:

            message = "PAGE FAULT — Page is not in memory."
            color = DANGER

            if item["replaced"] is not None:

                message += (
                    f" Replaced page: {item['replaced']}."
                )

        self.status_label.config(
            text=message,
            fg=color
        )

        rows = self.trace_table.get_children()

        if self.current_step <= len(rows):

            selected_row = rows[self.current_step - 1]

            self.trace_table.selection_set(
                selected_row
            )

            self.trace_table.focus(
                selected_row
            )

            self.trace_table.see(
                selected_row
            )

    def next_step(self):

        if not self.result:
            return

        self.stop_autoplay()

        total_steps = len(self.result["trace"])

        if self.current_step < total_steps:

            self.current_step += 1
            self.show_step()

        else:
            self.stop_autoplay()

    def previous_step(self):

        if not self.result:
            return

        self.stop_autoplay()

        if self.current_step > 0:

            self.current_step -= 1
            self.show_step()

    def reset_playback(self):

        self.stop_autoplay()

        if not self.result:
            return

        self.current_step = 0
        self.show_step()

    # =====================================
    # AUTO PLAY
    # =====================================

    def toggle_autoplay(self):

        if not self.result:
            messagebox.showinfo(
                "No Simulation",
                "Run a simulation first."
            )
            return

        if self.autoplay_running:
            self.stop_autoplay()
            return

        if self.current_step >= len(self.result["trace"]):
            self.current_step = 0
            self.show_step()

        self.autoplay_running = True

        self.autoplay_button.config(
            text="PAUSE",
            bg=DANGER
        )

        self.autoplay_tick()

    def autoplay_tick(self):

        if not self.autoplay_running:
            return

        if not self.result:
            self.stop_autoplay()
            return

        if self.current_step < len(self.result["trace"]):

            self.current_step += 1
            self.show_step()

            self.autoplay_job = self.root.after(
                800,
                self.autoplay_tick
            )

        else:
            self.stop_autoplay()

    def stop_autoplay(self):

        self.autoplay_running = False

        if self.autoplay_job is not None:

            try:
                self.root.after_cancel(
                    self.autoplay_job
                )
            except tk.TclError:
                pass

            self.autoplay_job = None

        if hasattr(self, "autoplay_button"):

            self.autoplay_button.config(
                text="AUTO PLAY",
                bg=ACCENT
            )


    # =====================================
    # RANDOM REFERENCE GENERATOR
    # =====================================

    def open_random_generator(self):

        window = tk.Toplevel(self.root)

        window.title("Random Reference Generator")
        window.geometry("420x380")
        window.minsize(400, 350)
        window.resizable(False, False)
        window.configure(bg=BG)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="RANDOM GENERATOR",
            font=("Segoe UI", 17, "bold"),
            fg=TEXT,
            bg=BG
        ).pack(pady=(20, 5))

        tk.Label(
            window,
            text="Generate a random page-reference string.",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=BG
        ).pack(pady=(0, 20))

        fields = tk.Frame(window, bg=PANEL, padx=20, pady=18)
        fields.pack(fill="x", padx=25)

        # REFERENCE LENGTH

        tk.Label(
            fields,
            text="Number of references",
            font=("Segoe UI", 9, "bold"),
            fg=TEXT,
            bg=PANEL
        ).pack(anchor="w")

        length_entry = tk.Entry(
            fields,
            font=("Segoe UI", 11),
            bg=PANEL_LIGHT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat"
        )

        length_entry.pack(fill="x", ipady=7, pady=(5, 15))
        length_entry.insert(0, "12")

        # MAXIMUM PAGE NUMBER

        tk.Label(
            fields,
            text="Maximum page number",
            font=("Segoe UI", 9, "bold"),
            fg=TEXT,
            bg=PANEL
        ).pack(anchor="w")

        max_page_entry = tk.Entry(
            fields,
            font=("Segoe UI", 11),
            bg=PANEL_LIGHT,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat"
        )

        max_page_entry.pack(fill="x", ipady=7, pady=(5, 0))
        max_page_entry.insert(0, "9")

        length_entry.focus_set()
        length_entry.select_range(0, tk.END)

        run_after = tk.BooleanVar(value=True)

        # GENERATE BUTTON

        def generate():

            try:

                length = int(length_entry.get())
                max_page = int(max_page_entry.get())

                if length <= 0:
                    raise ValueError(
                        "Reference length must be greater than zero."
                    )

                if length > 100:
                    raise ValueError(
                        "Maximum reference length is 100."
                    )

                if max_page < 0:
                    raise ValueError(
                        "Maximum page number cannot be negative."
                    )

                if max_page > 999:
                    raise ValueError(
                        "Maximum page number cannot exceed 999."
                    )

                generated_pages = [
                    random.randint(0, max_page)
                    for _ in range(length)
                ]

                generated_string = " ".join(
                    map(str, generated_pages)
                )

                self.page_entry.delete(0, tk.END)
                self.page_entry.insert(0, generated_string)

                window.destroy()

                if run_after.get():
                    self.run_simulation()
                else:
                    self.clear_results(
                        "References updated. Run a simulation to begin."
                    )

            except ValueError as error:

                messagebox.showerror(
                    "Invalid Settings",
                    str(error),
                    parent=window
                )

        length_entry.bind("<Return>", lambda event: generate())
        max_page_entry.bind("<Return>", lambda event: generate())

        tk.Checkbutton(
            fields,
            text="Run simulation after generating",
            variable=run_after,
            font=("Segoe UI", 9),
            fg=TEXT,
            bg=PANEL,
            selectcolor=PANEL_LIGHT,
            activebackground=PANEL,
            activeforeground=TEXT
        ).pack(anchor="w", pady=(12, 0))

        generate_button = self.create_control_button(
            window,
            "GENERATE REFERENCES",
            generate,
            ACCENT
        )
        generate_button.pack(pady=18, ipadx=8)


    # =====================================
    # COMPARE ALL ALGORITHMS
    # =====================================

    def compare_algorithms(self):

        try:

            reference_string, frame_count = self.get_user_input()

            self.stop_autoplay()

            show_comparison(
                self.root,
                reference_string,
                frame_count
            )

        except ValueError as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Comparison Error",
                str(error)
            )

    # =====================================
    # APPLICATION EXIT
    # =====================================

    def close_app(self):

        self.stop_autoplay()
        self.root.destroy()


# =====================================
# LAUNCH APPLICATION
# =====================================

def launch_app():

    root = tk.Tk()

    app = FrameFlowApp(root)

    root.mainloop()


if __name__ == "__main__":
    launch_app()
