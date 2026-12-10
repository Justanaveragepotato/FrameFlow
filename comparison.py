import tkinter as tk

from simulator import run_simulation


BG = "#101827"
PANEL = "#1B2638"
PANEL_LIGHT = "#243249"
GRID = "#2A3A52"
ACCENT = "#3B82F6"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
SUCCESS = "#22C55E"
DANGER = "#EF4444"
WINNER_BG = "#143D2B"

ALGORITHMS = ["FIFO", "LRU", "OPTIMAL"]

FULL_NAMES = {
    "FIFO": "First-In, First-Out",
    "LRU": "Least Recently Used",
    "OPTIMAL": "Optimal Page Replacement"
}


def show_comparison(parent, reference_string, frame_count):

    results = {}

    for algorithm in ALGORITHMS:
        results[algorithm] = run_simulation(
            reference_string,
            frame_count,
            algorithm
        )

    lowest_faults = min(
        result["faults"]
        for result in results.values()
    )

    winners = [
        algorithm
        for algorithm in ALGORITHMS
        if results[algorithm]["faults"] == lowest_faults
    ]

    if len(winners) == 1:
        badge_text = f"BEST: {winners[0]}  •  {lowest_faults} FAULTS"
        summary = (
            f"{winners[0]} had the fewest page faults "
            f"({lowest_faults}) in this test."
        )
    else:
        badge_text = f"TIE: {', '.join(winners)}  •  {lowest_faults} FAULTS"
        summary = (
            f"{', '.join(winners)} tied with "
            f"{lowest_faults} page faults."
        )

    window = tk.Toplevel(parent)
    window.title("FrameFlow - Algorithm Comparison")
    window.geometry("900x680")
    window.minsize(760, 580)
    window.configure(bg=BG)

    # =====================================
    # HEADER
    # =====================================

    header = tk.Frame(window, bg=BG)
    header.pack(fill="x", padx=25, pady=(20, 12))

    title_box = tk.Frame(header, bg=BG)
    title_box.pack(side="left")

    tk.Label(
        title_box,
        text="ALGORITHM COMPARISON",
        font=("Segoe UI", 22, "bold"),
        fg=TEXT,
        bg=BG
    ).pack(anchor="w")

    tk.Label(
        title_box,
        text=f"{len(reference_string)} references  |  "
             f"{frame_count} memory frames",
        font=("Segoe UI", 10),
        fg=MUTED,
        bg=BG
    ).pack(anchor="w", pady=(4, 0))

    tk.Label(
        header,
        text=badge_text,
        font=("Segoe UI", 9, "bold"),
        fg=TEXT,
        bg=WINNER_BG,
        padx=14,
        pady=8
    ).pack(side="right")

    # =====================================
    # RESULTS TABLE
    # =====================================

    table_panel = tk.Frame(window, bg=PANEL)
    table_panel.pack(fill="x", padx=25, pady=(0, 16))

    table_header = tk.Frame(table_panel, bg=PANEL)
    table_header.pack(fill="x", padx=18, pady=(14, 8))

    tk.Label(
        table_header,
        text="PERFORMANCE RESULTS",
        font=("Segoe UI", 11, "bold"),
        fg=TEXT,
        bg=PANEL
    ).pack(side="left")

    tk.Label(
        table_header,
        text="SAME INPUT  •  SAME FRAMES",
        font=("Segoe UI", 8, "bold"),
        fg=MUTED,
        bg=PANEL
    ).pack(side="right")

    grid_frame = tk.Frame(table_panel, bg=PANEL)
    grid_frame.pack(fill="x", padx=18, pady=(0, 12))

    for column in range(5):
        grid_frame.columnconfigure(column, weight=1)

    headers = [
        "ALGORITHM",
        "HITS",
        "FAULTS",
        "HIT RATE",
        "FAULT RATE"
    ]

    for column, title in enumerate(headers):
        tk.Label(
            grid_frame,
            text=title,
            bg=PANEL_LIGHT,
            fg=MUTED,
            font=("Segoe UI", 8, "bold"),
            anchor="center",
            pady=6
        ).grid(
            row=0,
            column=column,
            sticky="ew",
            padx=1
        )

    for row_index, algorithm in enumerate(ALGORITHMS, start=1):

        result = results[algorithm]
        total = result["hits"] + result["faults"]

        hit_rate = result["hits"] / total * 100
        fault_rate = result["faults"] / total * 100

        is_winner = algorithm in winners
        row_bg = WINNER_BG if is_winner else PANEL_LIGHT

        algorithm_text = algorithm

        if is_winner:
            algorithm_text = f"★ {algorithm}"

        values = [
            algorithm_text,
            result["hits"],
            result["faults"],
            f"{hit_rate:.2f}%",
            f"{fault_rate:.2f}%"
        ]

        colors = [
            SUCCESS if is_winner else TEXT,
            SUCCESS,
            SUCCESS if is_winner else DANGER,
            SUCCESS,
            DANGER
        ]

        for column, (value, color) in enumerate(zip(values, colors)):
            tk.Label(
                grid_frame,
                text=str(value),
                bg=row_bg,
                fg=color,
                font=("Segoe UI", 10, "bold"),
                anchor="center"
            ).grid(
                row=row_index,
                column=column,
                sticky="ew",
                padx=1,
                pady=(3 if column == 0 else 0, 3 if column == 0 else 0)
            )

    tk.Label(
        table_panel,
        text=" • ".join(
            f"{name} = {full_name}"
            for name, full_name in FULL_NAMES.items()
        ),
        font=("Segoe UI", 8),
        fg=MUTED,
        bg=PANEL
    ).pack(anchor="w", padx=18, pady=(0, 12))

    # =====================================
    # PAGE FAULT COMPARISON CHART
    # =====================================

    chart_panel = tk.Frame(window, bg=PANEL)
    chart_panel.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=(0, 12)
    )

    chart_header = tk.Frame(chart_panel, bg=PANEL)
    chart_header.pack(fill="x", padx=18, pady=(14, 4))

    tk.Label(
        chart_header,
        text="PAGE FAULT COMPARISON",
        font=("Segoe UI", 11, "bold"),
        fg=TEXT,
        bg=PANEL
    ).pack(side="left")

    tk.Label(
        chart_header,
        text="LOWER IS BETTER",
        font=("Segoe UI", 8, "bold"),
        fg=MUTED,
        bg=PANEL
    ).pack(side="right")

    chart = tk.Canvas(
        chart_panel,
        bg=PANEL,
        highlightthickness=0,
        height=250
    )

    chart.pack(fill="both", expand=True, padx=15, pady=8)

    def draw_chart(event=None):

        try:
            if not chart.winfo_exists():
                return
        except tk.TclError:
            return

        chart.delete("all")

        width = chart.winfo_width()
        height = chart.winfo_height()

        if width < 100 or height < 100:
            return

        left = 90
        right = width - 45
        top = 18
        bottom = height - 40

        max_faults = max(
            result["faults"]
            for result in results.values()
        )
        max_faults = max(max_faults, 1)

        plot_width = max(right - left - 70, 1)

        # Gridlines and value markers.
        for step in range(5):
            x = left + plot_width * step / 4
            chart.create_line(
                x,
                top,
                x,
                bottom,
                fill=GRID,
                width=1
            )
            chart.create_text(
                x,
                bottom + 12,
                text=str(round(max_faults * step / 4)),
                fill=MUTED,
                font=("Segoe UI", 8)
            )

        bar_height = 30
        gap = (bottom - top - len(ALGORITHMS) * bar_height) / (
            len(ALGORITHMS) + 1
        )

        for index, algorithm in enumerate(ALGORITHMS):

            faults = results[algorithm]["faults"]
            y = top + gap + index * (bar_height + gap)

            bar_width = plot_width * faults / max_faults
            color = SUCCESS if algorithm in winners else ACCENT

            chart.create_text(
                left - 12,
                y + bar_height / 2,
                text=algorithm,
                fill=TEXT,
                font=("Segoe UI", 9, "bold"),
                anchor="e"
            )

            chart.create_rectangle(
                left,
                y,
                left + bar_width,
                y + bar_height,
                fill=color,
                outline=""
            )

            chart.create_text(
                left + bar_width + 10,
                y + bar_height / 2,
                text=str(faults),
                fill=TEXT,
                font=("Segoe UI", 10, "bold"),
                anchor="w"
            )

            if algorithm in winners:
                chart.create_text(
                    left + bar_width + 42,
                    y + bar_height / 2,
                    text="BEST",
                    fill=SUCCESS,
                    font=("Segoe UI", 8, "bold"),
                    anchor="w"
                )

        chart.create_text(
            (left + right) / 2,
            height - 8,
            text="Number of page faults",
            fill=MUTED,
            font=("Segoe UI", 8)
        )

    chart.bind("<Configure>", draw_chart)
    window.after(100, draw_chart)

    # =====================================
    # SUMMARY
    # =====================================

    tk.Label(
        window,
        text=f"✓ {summary}",
        bg=BG,
        fg=SUCCESS,
        font=("Segoe UI", 11, "bold"),
        wraplength=820
    ).pack(pady=(0, 20))
