# -*- coding: utf-8 -*-
"""
DBDocGenPlus - Main Launcher
Provides a menu-driven GUI to launch the available tools:
  - Reverse Engineer: Database documentation generator
  - Generate ERD Diagram: Entity-Relationship diagram creator
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

# Root of the project (folder containing this file)
# When frozen by PyInstaller, __file__ is the exe; otherwise the .py source.
BASE_DIR = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) \
           else Path(__file__).resolve().parent

# Tool entry points — prefer standalone .exe when running frozen, fall back to .py
if getattr(sys, 'frozen', False):
    REVERSE_ENGINEER_EXEC = BASE_DIR / "DbDocGen.exe"
    ERD_CREATOR_EXEC      = BASE_DIR / "ERDGen.exe"
else:
    REVERSE_ENGINEER_EXEC = None
    ERD_CREATOR_EXEC      = None

REVERSE_ENGINEER_SCRIPT = BASE_DIR / "ReverseEngineer" / "dbdocgen.py"
ERD_CREATOR_SCRIPT      = BASE_DIR / "ErdCreator"      / "erd_gui.py"


def launch_tool(script_path: Path, label: str, exe_path: Path = None) -> None:
    """Launch a sub-tool. Uses a bundled .exe when frozen, otherwise runs the .py script."""
    # Prefer the standalone exe (frozen distribution)
    if exe_path and exe_path.exists():
        try:
            subprocess.Popen([str(exe_path)], cwd=str(exe_path.parent))
        except Exception as exc:
            messagebox.showerror("Launch Error", f"Failed to start '{label}':\n{exc}")
        return

    # Fallback: run the .py script with the current Python interpreter
    if not script_path.exists():
        messagebox.showerror(
            "File Not Found",
            f"Could not find the executable or script for '{label}'.\n"
            f"Expected: {exe_path or script_path}"
        )
        return

    try:
        subprocess.Popen(
            [sys.executable, str(script_path)],
            cwd=str(script_path.parent),
        )
    except Exception as exc:
        messagebox.showerror("Launch Error", f"Failed to start '{label}':\n{exc}")


class LauncherApp:
    # ── colour / font palette ────────────────────────────────────────────────
    BG          = "#1e2230"
    PANEL_BG    = "#262d3d"
    ACCENT      = "#4f8ef7"
    ACCENT_DARK = "#3a6fd8"
    BTN_FG      = "#ffffff"
    TITLE_FG    = "#e8eaf0"
    SUB_FG      = "#9aa3b8"
    EXIT_BG     = "#c0392b"
    EXIT_HOVER  = "#a93226"

    FONT_TITLE  = ("Segoe UI", 20, "bold")
    FONT_SUB    = ("Segoe UI", 10)
    FONT_BTN    = ("Segoe UI", 12, "bold")
    FONT_DESC   = ("Segoe UI", 9)

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self._build_window()
        self._build_header()
        self._build_buttons()
        self._build_footer()

    # ── window setup ────────────────────────────────────────────────────────
    def _build_window(self) -> None:
        self.root.title("DBDocGenPlus – Launcher")
        self.root.configure(bg=self.BG)
        self.root.resizable(False, False)

        # Centre on screen
        w, h = 520, 520
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x  = (sw - w) // 2
        y  = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ── header ───────────────────────────────────────────────────────────────
    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=self.BG)
        header.pack(pady=(30, 10), padx=30, fill="x")

        tk.Label(
            header,
            text="DBDocGenPlus",
            font=self.FONT_TITLE,
            fg=self.TITLE_FG,
            bg=self.BG,
        ).pack()

        tk.Label(
            header,
            text="Database Documentation & ERD Generation Suite",
            font=self.FONT_SUB,
            fg=self.SUB_FG,
            bg=self.BG,
        ).pack(pady=(4, 0))

        # Separator line
        sep = tk.Frame(self.root, bg=self.ACCENT, height=2)
        sep.pack(fill="x", padx=30, pady=(12, 0))

    # ── tool buttons ─────────────────────────────────────────────────────────
    def _build_buttons(self) -> None:
        container = tk.Frame(self.root, bg=self.BG)
        container.pack(pady=20, padx=30, fill="both", expand=True)

        tools = [
            {
                "label":   "Reverse Engineer",
                "icon":    "🔍",
                "desc":    "Generate documentation from an existing database schema",
                "command": lambda: launch_tool(REVERSE_ENGINEER_SCRIPT, "Reverse Engineer", REVERSE_ENGINEER_EXEC),
            },
            {
                "label":   "Generate ERD Diagram",
                "icon":    "📊",
                "desc":    "Create Entity-Relationship diagrams from your data model",
                "command": lambda: launch_tool(ERD_CREATOR_SCRIPT, "Generate ERD Diagram", ERD_CREATOR_EXEC),
            },
        ]

        for tool in tools:
            self._make_tool_card(container, tool)

        # Spacer
        tk.Frame(container, bg=self.BG, height=10).pack()

        # Exit button
        exit_btn = tk.Button(
            container,
            text="✕   Exit",
            font=self.FONT_BTN,
            fg=self.BTN_FG,
            bg=self.EXIT_BG,
            activeforeground=self.BTN_FG,
            activebackground=self.EXIT_HOVER,
            relief="flat",
            cursor="hand2",
            width=20,
            pady=8,
            command=self.root.destroy,
        )
        exit_btn.pack(pady=(6, 0))
        self._bind_hover(exit_btn, self.EXIT_HOVER, self.EXIT_BG)

    def _make_tool_card(self, parent: tk.Frame, tool: dict) -> None:
        """Create a styled card-style button row for a tool."""
        card = tk.Frame(parent, bg=self.PANEL_BG, bd=0, relief="flat")
        card.pack(fill="x", pady=6)

        inner = tk.Frame(card, bg=self.PANEL_BG)
        inner.pack(fill="x", padx=16, pady=12)

        # Icon + label row
        top_row = tk.Frame(inner, bg=self.PANEL_BG)
        top_row.pack(fill="x")

        tk.Label(
            top_row,
            text=tool["icon"],
            font=("Segoe UI Emoji", 16),
            bg=self.PANEL_BG,
            fg=self.TITLE_FG,
        ).pack(side="left", padx=(0, 8))

        tk.Label(
            top_row,
            text=tool["label"],
            font=self.FONT_BTN,
            bg=self.PANEL_BG,
            fg=self.TITLE_FG,
            anchor="w",
        ).pack(side="left")

        # Description
        tk.Label(
            inner,
            text=tool["desc"],
            font=self.FONT_DESC,
            bg=self.PANEL_BG,
            fg=self.SUB_FG,
            anchor="w",
        ).pack(fill="x", pady=(4, 8))

        # Launch button
        btn = tk.Button(
            inner,
            text=f"  Launch  ›  ",
            font=("Segoe UI", 12, "bold"),
            fg=self.BTN_FG,
            bg=self.ACCENT,
            activeforeground=self.BTN_FG,
            activebackground=self.ACCENT_DARK,
            relief="flat",
            cursor="hand2",
            padx=24,
            pady=10,
            command=tool["command"],
        )
        btn.pack(anchor="e")
        self._bind_hover(btn, self.ACCENT_DARK, self.ACCENT)

    # ── footer ───────────────────────────────────────────────────────────────
    def _build_footer(self) -> None:
        sep = tk.Frame(self.root, bg="#333d52", height=1)
        sep.pack(fill="x", padx=0, side="bottom")

        tk.Label(
            self.root,
            text="DBDocGenPlus  •  Database Documentation Suite",
            font=("Segoe UI", 8),
            fg="#555e72",
            bg=self.BG,
        ).pack(side="bottom", pady=6)

    # ── helpers ──────────────────────────────────────────────────────────────
    @staticmethod
    def _bind_hover(widget: tk.Button, hover_color: str, normal_color: str) -> None:
        widget.bind("<Enter>", lambda _: widget.configure(bg=hover_color))
        widget.bind("<Leave>", lambda _: widget.configure(bg=normal_color))


def main() -> None:
    root = tk.Tk()
    LauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
