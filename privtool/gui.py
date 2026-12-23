# This file is part of PrivTool, see <https://github.com/MestreLion/privtool>
# License: GPLv3 or later, at your choice.

"""Native desktop interface for opening and editing Privateer save files."""

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from . import __about__ as about
from .database import BUNDLED_DATABASE, read_presets
from .model import (
    MAX_SIZE_CALLSIGN,
    MAX_SIZE_PLAYERNAME,
    MISSION_PROGRESS_COUNTS,
    PLOT_SITUATIONS,
    Save,
)


class PrivToolApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{about.__title__} - {about.__description__}")
        self.geometry("980x650")
        self.minsize(720, 480)
        self.save = None
        self.presets = []

        self._build_menu()
        self._build_ui()
        self._load_database(BUNDLED_DATABASE)

    def _build_menu(self):
        menu = tk.Menu(self)
        file_menu = tk.Menu(menu, tearoff=False)
        file_menu.add_command(label="Open Save...", accelerator="Ctrl+O", command=self.open_save)
        file_menu.add_command(label="Open PREDIT Database...", command=self.open_database)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_current)
        file_menu.add_command(label="Save Copy...", accelerator="Ctrl+Shift+S", command=self.save_copy)
        file_menu.add_separator()
        file_menu.add_command(label="Export Records as JSON...", command=self.export_records)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.destroy)
        menu.add_cascade(label="File", menu=file_menu)
        self.config(menu=menu)

        self.bind("<Control-o>", lambda _event: self.open_save())
        self.bind("<Control-s>", lambda _event: self.save_current())
        self.bind("<Control-Shift-s>", lambda _event: self.save_copy())

    def _build_ui(self):
        main = ttk.Frame(self, padding=10)
        main.pack(fill="both", expand=True)

        toolbar = ttk.Frame(main)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Button(toolbar, text="Open Save...", command=self.open_save).pack(side="left")
        ttk.Button(toolbar, text="Open Database...", command=self.open_database).pack(side="left", padx=(6, 0))
        ttk.Button(toolbar, text="Save", command=self.save_current).pack(side="left", padx=(6, 0))
        ttk.Button(toolbar, text="Save Copy...", command=self.save_copy).pack(side="left", padx=(6, 0))

        notebook = ttk.Notebook(main)
        notebook.pack(fill="both", expand=True)

        save_tab = ttk.Frame(notebook, padding=8)
        database_tab = ttk.Frame(notebook, padding=8)
        notebook.add(save_tab, text="Save")
        notebook.add(database_tab, text="PREDIT Database")

        identity = ttk.LabelFrame(save_tab, text="Identity", padding=8)
        identity.pack(fill="x")

        ttk.Label(identity, text="Player name").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.player_name = ttk.Entry(identity, width=30)
        self.player_name.grid(row=0, column=1, sticky="w")
        ttk.Label(identity, text=f"Maximum {MAX_SIZE_PLAYERNAME - 1} characters").grid(
            row=0, column=2, sticky="w", padx=8
        )

        ttk.Label(identity, text="Call sign").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=(8, 0))
        self.call_sign = ttk.Entry(identity, width=30)
        self.call_sign.grid(row=1, column=1, sticky="w", pady=(8, 0))
        ttk.Label(identity, text=f"Maximum {MAX_SIZE_CALLSIGN - 1} characters").grid(
            row=1, column=2, sticky="w", padx=8, pady=(8, 0)
        )

        plot = ttk.LabelFrame(save_tab, text="Plot Progress", padding=8)
        plot.pack(fill="x", pady=(10, 0))

        ttk.Label(plot, text="Story Mission Fixer").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.fixer_combo = ttk.Combobox(
            plot, values=tuple(PLOT_SITUATIONS.values()), state="readonly", width=24
        )
        self.fixer_combo.grid(row=0, column=1, sticky="w")
        self.fixer_combo.bind("<<ComboboxSelected>>", self._fixer_changed)

        ttk.Label(plot, text="Mission Progress").grid(row=0, column=2, sticky="w", padx=(16, 8))
        self.mission_progress_combo = ttk.Combobox(
            plot, state="readonly", width=16
        )
        self.mission_progress_combo.grid(row=0, column=3, sticky="w")
        ttk.Label(
            plot, text="Progress selection is not written to saves yet."
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))
        ttk.Button(
            plot, text="Reset to Mission 1", command=self.reset_mission_progress
        ).grid(row=1, column=3, sticky="e", pady=(6, 0))

        records = ttk.LabelFrame(save_tab, text="Records", padding=8)
        records.pack(fill="both", expand=True, pady=(10, 0))

        columns = ("value",)
        self.tree = ttk.Treeview(records, columns=columns, show="tree headings")
        self.tree.heading("#0", text="Record")
        self.tree.heading("value", text="Value")
        self.tree.column("#0", width=260, stretch=False)
        self.tree.column("value", width=600)

        scroll_y = ttk.Scrollbar(records, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(records, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        records.rowconfigure(0, weight=1)
        records.columnconfigure(0, weight=1)

        database_toolbar = ttk.Frame(database_tab)
        database_toolbar.pack(fill="x", pady=(0, 8))
        ttk.Button(database_toolbar, text="Open PRECS.DAT...", command=self.open_database).pack(side="left")

        database_split = ttk.Panedwindow(database_tab, orient="horizontal")
        database_split.pack(fill="both", expand=True)

        preset_frame = ttk.Frame(database_split)
        self.preset_list = tk.Listbox(preset_frame, exportselection=False)
        preset_scroll = ttk.Scrollbar(preset_frame, orient="vertical", command=self.preset_list.yview)
        self.preset_list.configure(yscrollcommand=preset_scroll.set)
        self.preset_list.pack(side="left", fill="both", expand=True)
        preset_scroll.pack(side="right", fill="y")
        database_split.add(preset_frame, weight=1)

        detail_frame = ttk.LabelFrame(database_split, text="Preset")
        self.preset_name = tk.StringVar(value="No database loaded")
        self.preset_description = tk.StringVar(value="")
        self.preset_hex = tk.StringVar(value="")
        ttk.Label(detail_frame, textvariable=self.preset_name, font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
        ttk.Label(detail_frame, textvariable=self.preset_description, wraplength=420, justify="left").pack(
            anchor="w", pady=(8, 8)
        )
        ttk.Label(detail_frame, text="Hex data").pack(anchor="w")
        hex_output = tk.Text(detail_frame, height=8, wrap="char")
        hex_output.pack(fill="both", expand=True)
        hex_output.configure(state="disabled")
        self.preset_hex_output = hex_output
        database_split.add(detail_frame, weight=2)

        self.preset_list.bind("<<ListboxSelect>>", self._show_preset)

        self.status = tk.StringVar(value="Open a Privateer save file")
        ttk.Label(main, textvariable=self.status, anchor="w").pack(fill="x", pady=(8, 0))

    def open_save(self):
        path = filedialog.askopenfilename(
            title="Open Privateer Save",
            filetypes=(("Privateer saves", "*.sav"), ("All files", "*.*")),
        )
        if not path:
            return
        self._load_path(path)

    def open_database(self):
        path = filedialog.askopenfilename(
            title="Open PREDIT Database",
            filetypes=(("PREDIT databases", "PRECS.DAT"), ("All files", "*.*")),
        )
        if not path:
            return
        self._load_database(path)

    def _load_database(self, path):
        try:
            presets = read_presets(path)
        except Exception as error:
            messagebox.showerror("Unable to open database", str(error))
            return

        self.presets = presets
        self.preset_list.delete(0, "end")
        for preset in presets:
            state = "" if preset.active else " [erased]"
            self.preset_list.insert("end", f"{preset.name} - {preset.description}{state}")

        if presets:
            self.preset_list.selection_set(0)
            self.preset_list.activate(0)
            self._show_preset()
        self.status.set(f"Loaded database {path}: {len(presets)} presets")

    def _fixer_changed(self, _event=None):
        fixer = self.fixer_combo.get()
        situation = next(
            (number for number, person in PLOT_SITUATIONS.items() if person == fixer),
            None,
        )
        if situation is None:
            self.mission_progress_combo.configure(values=())
            self.mission_progress_combo.set("")
            return

        progress_values = tuple(
            str(progress)
            for progress in range(1, MISSION_PROGRESS_COUNTS[situation] + 1)
        )
        self.mission_progress_combo.configure(values=progress_values)
        self.mission_progress_combo.set("")

    def _selected_situation(self):
        fixer = self.fixer_combo.get()
        return next(
            (number for number, person in PLOT_SITUATIONS.items() if person == fixer),
            None,
        )

    def reset_mission_progress(self):
        if "1" not in self.mission_progress_combo.cget("values"):
            self.status.set("Choose a Story Mission Fixer before resetting progress")
            return
        self.mission_progress_combo.set("1")
        self.status.set("Progress selection reset to mission 1 (not written to saves yet)")

    def _show_preset(self, _event=None):
        selection = self.preset_list.curselection()
        if not selection:
            return
        preset = self.presets[selection[0]]
        self.preset_name.set(preset.name)
        self.preset_description.set(preset.description or "No description")
        hex_text = " ".join(f"{byte:02X}" for byte in preset.data)
        self.preset_hex_output.configure(state="normal")
        self.preset_hex_output.delete("1.0", "end")
        self.preset_hex_output.insert("1.0", hex_text)
        self.preset_hex_output.configure(state="disabled")

    def _load_path(self, path):
        try:
            save = Save(path)
        except Exception as error:
            messagebox.showerror("Unable to open save", str(error))
            return

        self.save = save
        self.player_name.delete(0, "end")
        self.player_name.insert(0, save.player_name)
        self.call_sign.delete(0, "end")
        self.call_sign.insert(0, save.call_sign)
        if save.situation in PLOT_SITUATIONS:
            self.fixer_combo.set(PLOT_SITUATIONS[save.situation])
            self._fixer_changed()
        else:
            self.fixer_combo.set("")
            self.mission_progress_combo.configure(values=())
            self.mission_progress_combo.set("")
        self.title(f"{os.path.basename(path)} - Privateer Save Editor")
        self._populate_tree(save.records)
        self.status.set(f"Loaded {path}")

    def _populate_tree(self, records):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._add_records("", records)

    def _add_records(self, parent, records):
        if not isinstance(records, dict):
            return
        for name, value in records.items():
            if isinstance(value, dict):
                node = self.tree.insert(parent, "end", text=name, values=("[container]",))
                self._add_records(node, value)
            else:
                self.tree.insert(parent, "end", text=name, values=(str(value),))

    def _identity_values(self):
        player_name = self.player_name.get()
        call_sign = self.call_sign.get()
        if len(player_name.encode("ascii", "ignore")) > MAX_SIZE_PLAYERNAME - 1:
            raise ValueError(f"Player name is limited to {MAX_SIZE_PLAYERNAME - 1} characters")
        if len(call_sign.encode("ascii", "ignore")) > MAX_SIZE_CALLSIGN - 1:
            raise ValueError(f"Call sign is limited to {MAX_SIZE_CALLSIGN - 1} characters")
        try:
            player_name.encode("ascii")
            call_sign.encode("ascii")
        except UnicodeEncodeError as error:
            raise ValueError("Player names and call signs must use ASCII characters") from error
        return player_name, call_sign

    def save_current(self):
        if not self.save:
            self.open_save()
            return
        try:
            player_name, call_sign = self._identity_values()
            self.save.player_name = player_name
            self.save.call_sign = call_sign
            situation = self._selected_situation()
            if situation is not None:
                self.save.situation = situation
            self.save.save()
        except Exception as error:
            messagebox.showerror("Unable to save", str(error))
            return
        progress_note = (
            " (mission progress selection not written)"
            if self.mission_progress_combo.get()
            else ""
        )
        self.status.set(f"Saved {self.save.path}{progress_note}")

    def save_copy(self):
        if not self.save:
            self.open_save()
            return
        path = filedialog.asksaveasfilename(
            title="Save Copy",
            defaultextension=".sav",
            filetypes=(("Privateer saves", "*.sav"), ("All files", "*.*")),
        )
        if not path:
            return
        try:
            player_name, call_sign = self._identity_values()
            self.save.player_name = player_name
            self.save.call_sign = call_sign
            situation = self._selected_situation()
            if situation is not None:
                self.save.situation = situation
            self.save.save(path)
        except Exception as error:
            messagebox.showerror("Unable to save copy", str(error))
            return
        progress_note = (
            " (mission progress selection not written)"
            if self.mission_progress_combo.get()
            else ""
        )
        self.status.set(f"Saved copy {path}{progress_note}")

    def export_records(self):
        if not self.save:
            messagebox.showinfo("No save loaded", "Open a save file before exporting records.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Records",
            defaultextension=".json",
            filetypes=(("JSON", "*.json"), ("All files", "*.*")),
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as output:
                json.dump(self.save.records, output, indent=2)
        except Exception as error:
            messagebox.showerror("Unable to export", str(error))
            return
        self.status.set(f"Exported records to {path}")


def main():
    app = PrivToolApp()
    app.mainloop()

