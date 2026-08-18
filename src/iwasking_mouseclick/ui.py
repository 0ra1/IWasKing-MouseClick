from __future__ import annotations

import time
import tkinter as tk
from tkinter import messagebox, scrolledtext, simpledialog, ttk
from pathlib import Path

import keyboard

from .brand import (
    APP_NAME,
    APP_SUBTITLE,
    APP_VERSION,
    AUTHOR,
    BODY_FONT,
    BRASS,
    BRASS_LIGHT,
    DANGER,
    DISPLAY_FONT,
    INK,
    IVORY,
    LINE,
    MUTED,
    PAPER,
    ROYAL_DEEP,
    ROYAL_INK,
    ROYAL_SOFT,
    SUCCESS,
    UTILITY_FONT,
    WINDOW_TITLE,
)
from .core import ProfileStore, Shortcut, normalize_keys
from .paths import application_dir, resource_path
from .win_actions import click_at, cursor_position, foreground_window_title


class MainApp(tk.Tk):
    def __init__(
        self,
        base_dir: Path | None = None,
        *,
        enable_hooks: bool = True,
    ) -> None:
        super().__init__()
        self.base_dir = Path(base_dir) if base_dir else application_dir()
        self.store = ProfileStore(self.base_dir, foreground_window_title)
        self.enable_hooks = enable_hooks
        self.hook_handle = None
        self.editor_hook_handle = None
        self.editor_open = False
        self._pressed_keys: set[str] = set()
        self._pending_combo: str | None = None
        self._pending_trigger_id: str | None = None
        self._auto_timer_id: str | None = None
        self._last_triggered_combo: str | None = None
        self._last_trigger_time = 0.0
        self.log_lines: list[str] = []
        self.log_window: tk.Toplevel | None = None
        self.log_text: scrolledtext.ScrolledText | None = None

        self.title(WINDOW_TITLE)
        self.geometry("1080x700")
        self.minsize(940, 620)
        self.configure(bg=IVORY)
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.bind("<FocusOut>", self.on_focus_out)
        self.bind("<Control-n>", lambda _event: self.add_shortcut())
        self.bind("<Delete>", lambda _event: self.delete_selected())
        self.bind("<F1>", lambda _event: self.show_about())

        icon_path = resource_path("iwasking.ico")
        if icon_path.exists():
            try:
                self.iconbitmap(str(icon_path))
            except tk.TclError:
                pass

        self._configure_styles()
        self._build_layout()
        self.refresh_all()
        self._apply_mode_ui()
        if self.enable_hooks:
            self._start_keyboard_hook()
        self._schedule_auto_switch()
        self.set_status("READY · 快捷键监听已就绪", SUCCESS)

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("App.TFrame", background=IVORY)
        style.configure("Paper.TFrame", background=PAPER)
        style.configure("Royal.TFrame", background=ROYAL_INK)
        style.configure(
            "Title.TLabel",
            background=IVORY,
            foreground=INK,
            font=(BODY_FONT, 19, "bold"),
        )
        style.configure(
            "Eyebrow.TLabel",
            background=IVORY,
            foreground=BRASS,
            font=(UTILITY_FONT, 8, "bold"),
        )
        style.configure(
            "Section.TLabel",
            background=IVORY,
            foreground=ROYAL_INK,
            font=(BODY_FONT, 10, "bold"),
        )
        style.configure(
            "Meta.TLabel",
            background=IVORY,
            foreground=MUTED,
            font=(BODY_FONT, 9),
        )
        style.configure(
            "Primary.TButton",
            background=ROYAL_INK,
            foreground=PAPER,
            bordercolor=ROYAL_INK,
            focusthickness=0,
            padding=(18, 9),
            font=(BODY_FONT, 9, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[("active", ROYAL_SOFT), ("pressed", ROYAL_DEEP)],
        )
        style.configure(
            "Gold.TButton",
            background=BRASS,
            foreground=ROYAL_DEEP,
            bordercolor=BRASS,
            focusthickness=0,
            padding=(16, 9),
            font=(BODY_FONT, 9, "bold"),
        )
        style.map("Gold.TButton", background=[("active", BRASS_LIGHT)])
        style.configure(
            "Quiet.TButton",
            background=PAPER,
            foreground=INK,
            bordercolor=LINE,
            focusthickness=0,
            padding=(14, 8),
            font=(BODY_FONT, 9),
        )
        style.map("Quiet.TButton", background=[("active", IVORY)])
        style.configure(
            "Danger.TButton",
            background=PAPER,
            foreground=DANGER,
            bordercolor=LINE,
            focusthickness=0,
            padding=(14, 8),
            font=(BODY_FONT, 9),
        )
        style.map("Danger.TButton", background=[("active", "#F7E9E5")])
        style.configure(
            "King.Treeview",
            background=PAPER,
            fieldbackground=PAPER,
            foreground=INK,
            bordercolor=LINE,
            rowheight=36,
            font=(BODY_FONT, 9),
        )
        style.configure(
            "King.Treeview.Heading",
            background=ROYAL_INK,
            foreground=PAPER,
            bordercolor=ROYAL_INK,
            padding=(8, 9),
            font=(BODY_FONT, 9, "bold"),
        )
        style.map(
            "King.Treeview",
            background=[("selected", BRASS_LIGHT)],
            foreground=[("selected", ROYAL_DEEP)],
        )
        style.configure(
            "King.TCombobox",
            fieldbackground=PAPER,
            background=PAPER,
            foreground=INK,
            bordercolor=LINE,
            arrowsize=14,
            padding=(8, 6),
            font=(BODY_FONT, 9),
        )

    def _build_layout(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = tk.Frame(self, bg=ROYAL_INK, width=228)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(5, weight=1)
        self._build_brand_sidebar(sidebar)

        content = ttk.Frame(self, style="App.TFrame", padding=(28, 22, 28, 18))
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(2, weight=1)

        header = ttk.Frame(content, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        ttk.Label(header, text="KEY → XY / DESKTOP CONTROL", style="Eyebrow.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(header, text="快捷键坐标映射", style="Title.TLabel").grid(
            row=1, column=0, sticky="w", pady=(3, 0)
        )

        controls = ttk.Frame(header, style="App.TFrame")
        controls.grid(row=0, column=1, rowspan=2, sticky="e")
        ttk.Label(controls, text="配置", style="Meta.TLabel").grid(row=0, column=0, sticky="w")
        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(
            controls,
            textvariable=self.profile_var,
            state="readonly",
            width=22,
            style="King.TCombobox",
        )
        self.profile_combo.grid(row=1, column=0, padx=(0, 10))
        self.profile_combo.bind("<<ComboboxSelected>>", self.on_profile_selected)
        self.mode_var = tk.StringVar()
        self.mode_button = ttk.Button(
            controls,
            textvariable=self.mode_var,
            style="Gold.TButton",
            command=self.toggle_mode,
        )
        self.mode_button.grid(row=1, column=1)

        divider = tk.Frame(content, bg=LINE, height=1)
        divider.grid(row=1, column=0, sticky="ew", pady=(20, 14))

        table_card = tk.Frame(content, bg=PAPER, highlightbackground=LINE, highlightthickness=1)
        table_card.grid(row=2, column=0, sticky="nsew")
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        table_header = tk.Frame(table_card, bg=PAPER)
        table_header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(13, 10))
        self.count_var = tk.StringVar(value="0 条映射")
        tk.Label(
            table_header,
            text="当前映射",
            bg=PAPER,
            fg=ROYAL_INK,
            font=(BODY_FONT, 10, "bold"),
        ).pack(side="left")
        tk.Label(
            table_header,
            textvariable=self.count_var,
            bg=PAPER,
            fg=MUTED,
            font=(UTILITY_FONT, 8),
        ).pack(side="right")

        columns = ("combo", "name", "x", "y")
        self.tree = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings",
            style="King.Treeview",
            selectmode="browse",
        )
        self.tree.heading("combo", text="组合键")
        self.tree.heading("name", text="功能名称")
        self.tree.heading("x", text="X 坐标")
        self.tree.heading("y", text="Y 坐标")
        self.tree.column("combo", width=190, anchor="center")
        self.tree.column("name", width=280, anchor="w")
        self.tree.column("x", width=110, anchor="center")
        self.tree.column("y", width=110, anchor="center")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(14, 0), pady=(0, 14))
        self.tree.bind("<Double-1>", lambda _event: self.modify_shortcut())
        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        scroll.grid(row=1, column=1, sticky="ns", padx=(0, 14), pady=(0, 14))
        self.tree.configure(yscrollcommand=scroll.set)

        actions = ttk.Frame(content, style="App.TFrame")
        actions.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        ttk.Button(actions, text="＋ 添加映射", style="Primary.TButton", command=self.add_shortcut).pack(
            side="left"
        )
        ttk.Button(actions, text="修改", style="Quiet.TButton", command=self.modify_shortcut).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(actions, text="删除", style="Danger.TButton", command=self.delete_selected).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(actions, text="清空", style="Quiet.TButton", command=self.clear_all).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(actions, text="恢复默认", style="Quiet.TButton", command=self.restore_defaults).pack(
            side="left", padx=(8, 0)
        )

        profile_row = tk.Frame(content, bg=IVORY)
        profile_row.grid(row=4, column=0, sticky="ew", pady=(18, 0))
        tk.Label(
            profile_row,
            text="PROFILE MANAGEMENT",
            bg=IVORY,
            fg=BRASS,
            font=(UTILITY_FONT, 8, "bold"),
        ).pack(side="left")
        ttk.Button(profile_row, text="新建配置", style="Quiet.TButton", command=self.create_profile).pack(
            side="right"
        )
        ttk.Button(profile_row, text="删除配置", style="Danger.TButton", command=self.delete_profile).pack(
            side="right", padx=(0, 8)
        )
        ttk.Button(profile_row, text="设为默认", style="Quiet.TButton", command=self.set_default_profile).pack(
            side="right", padx=(0, 8)
        )

        status_frame = tk.Frame(content, bg=IVORY)
        status_frame.grid(row=5, column=0, sticky="ew", pady=(15, 0))
        self.status_dot = tk.Label(status_frame, text="●", bg=IVORY, fg=SUCCESS, font=(BODY_FONT, 8))
        self.status_dot.pack(side="left")
        self.status_var = tk.StringVar(value="READY")
        tk.Label(
            status_frame,
            textvariable=self.status_var,
            bg=IVORY,
            fg=MUTED,
            font=(UTILITY_FONT, 8),
        ).pack(side="left", padx=(6, 0))
        ttk.Button(status_frame, text="日志", style="Quiet.TButton", command=self.show_log).pack(side="right")
        ttk.Button(status_frame, text="关于", style="Quiet.TButton", command=self.show_about).pack(
            side="right", padx=(0, 8)
        )

    def _build_brand_sidebar(self, sidebar: tk.Frame) -> None:
        crown = tk.Canvas(sidebar, width=170, height=72, bg=ROYAL_INK, highlightthickness=0)
        crown.grid(row=0, column=0, padx=28, pady=(34, 8), sticky="w")
        crown.create_line(
            12,
            48,
            35,
            23,
            61,
            44,
            85,
            15,
            109,
            44,
            135,
            23,
            158,
            48,
            fill=BRASS,
            width=2,
        )
        crown.create_line(12, 48, 158, 48, fill=BRASS_LIGHT, width=1)
        for x, y in ((35, 23), (85, 15), (135, 23)):
            crown.create_oval(x - 4, y - 4, x + 4, y + 4, fill=BRASS, outline=ROYAL_INK)
        crown.create_text(85, 64, text="X  ·  Y", fill=BRASS_LIGHT, font=(UTILITY_FONT, 8, "bold"))

        tk.Label(
            sidebar,
            text="IWasKing",
            bg=ROYAL_INK,
            fg=PAPER,
            font=(DISPLAY_FONT, 22, "bold"),
        ).grid(row=1, column=0, padx=28, sticky="w")
        tk.Label(
            sidebar,
            text="MOUSECLICK / 9.0",
            bg=ROYAL_INK,
            fg=BRASS,
            font=(UTILITY_FONT, 8, "bold"),
        ).grid(row=2, column=0, padx=29, pady=(4, 28), sticky="w")

        self.side_profile_var = tk.StringVar()
        self.side_mode_var = tk.StringVar()
        meta = tk.Frame(sidebar, bg=ROYAL_INK)
        meta.grid(row=3, column=0, padx=28, sticky="ew")
        self._sidebar_meta(meta, "ACTIVE PROFILE", self.side_profile_var, 0)
        self._sidebar_meta(meta, "CONTROL MODE", self.side_mode_var, 2)

        guide = tk.Frame(sidebar, bg=ROYAL_SOFT, height=1)
        guide.grid(row=4, column=0, padx=28, pady=28, sticky="ew")

        signature = tk.Frame(sidebar, bg=ROYAL_INK)
        signature.grid(row=6, column=0, padx=28, pady=28, sticky="sw")
        tk.Label(
            signature,
            text="DESIGNED & BUILT BY",
            bg=ROYAL_INK,
            fg="#8E96AD",
            font=(UTILITY_FONT, 7, "bold"),
        ).pack(anchor="w")
        tk.Label(
            signature,
            text=AUTHOR,
            bg=ROYAL_INK,
            fg=BRASS_LIGHT,
            font=(DISPLAY_FONT, 13, "bold"),
        ).pack(anchor="w", pady=(3, 0))

    @staticmethod
    def _sidebar_meta(parent: tk.Frame, label: str, variable: tk.StringVar, row: int) -> None:
        tk.Label(
            parent,
            text=label,
            bg=ROYAL_INK,
            fg="#8E96AD",
            font=(UTILITY_FONT, 7, "bold"),
        ).grid(row=row, column=0, sticky="w")
        tk.Label(
            parent,
            textvariable=variable,
            bg=ROYAL_INK,
            fg=PAPER,
            font=(BODY_FONT, 10, "bold"),
        ).grid(row=row + 1, column=0, sticky="w", pady=(3, 15))

    def refresh_all(self) -> None:
        self.refresh_shortcuts()
        self.refresh_profiles()

    def refresh_shortcuts(self) -> None:
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)
        shortcuts = self.store.list_shortcuts()
        for index, item in enumerate(shortcuts):
            self.tree.insert(
                "",
                "end",
                iid=item.combo,
                values=(item.combo, item.name or "未命名", item.x, item.y),
                tags=("even" if index % 2 == 0 else "odd",),
            )
        self.tree.tag_configure("even", background=PAPER)
        self.tree.tag_configure("odd", background="#FAF7F0")
        self.count_var.set(f"{len(shortcuts)} 条映射")
        self.side_profile_var.set(self.store.current_name)

    def refresh_profiles(self) -> None:
        names = self.store.profile_names()
        self.profile_combo["values"] = names
        self.profile_var.set(self.store.current_name)
        self.side_profile_var.set(self.store.current_name)

    def _apply_mode_ui(self) -> None:
        mode_text = "自动模式" if self.store.auto_mode else "手动模式"
        self.mode_var.set(mode_text)
        self.side_mode_var.set("AUTO" if self.store.auto_mode else "MANUAL")
        self.profile_combo.configure(state="disabled" if self.store.auto_mode else "readonly")

    def toggle_mode(self) -> None:
        self.store.auto_mode = not self.store.auto_mode
        self.store.save_preferences()
        self._apply_mode_ui()
        text = "自动模式：窗口标题匹配配置" if self.store.auto_mode else "手动模式：自行选择配置"
        self.log(text)
        self.set_status(text, BRASS)

    def on_profile_selected(self, _event=None) -> None:
        if self.store.switch_profile(self.profile_var.get()):
            self.refresh_all()
            self.log(f"切换配置：{self.store.current_name}")
            self.set_status(f"PROFILE · {self.store.current_name}", SUCCESS)

    def selected_combo(self) -> str | None:
        selected = self.tree.selection()
        return selected[0] if selected else None

    def add_shortcut(self) -> None:
        self._open_editor(None)

    def modify_shortcut(self) -> None:
        combo = self.selected_combo()
        if not combo:
            self.set_status("请先选择一条映射", BRASS)
            return
        self._open_editor(self.store.shortcuts[combo])

    def _open_editor(self, shortcut: Shortcut | None) -> None:
        if self.editor_open:
            return
        self.editor_open = True
        self._pressed_keys.clear()
        window = tk.Toplevel(self)
        window.title("编辑映射" if shortcut else "添加映射")
        window.geometry("560x430")
        window.resizable(False, False)
        window.configure(bg=IVORY)
        window.transient(self)
        window.grab_set()

        state = {
            "recorded": set(),
            "last_combo": set(shortcut.keys) if shortcut else set(),
            "position": (shortcut.x, shortcut.y) if shortcut else None,
            "recording": False,
        }
        name_var = tk.StringVar(value=shortcut.name if shortcut else "")
        combo_var = tk.StringVar(
            value=shortcut.combo if shortcut else "点击“录入组合键”开始"
        )
        pos_var = tk.StringVar(
            value=f"{shortcut.x}, {shortcut.y}" if shortcut else "尚未获取"
        )

        shell = tk.Frame(window, bg=IVORY, padx=30, pady=25)
        shell.pack(fill="both", expand=True)
        tk.Label(
            shell,
            text="SHORTCUT → COORDINATE",
            bg=IVORY,
            fg=BRASS,
            font=(UTILITY_FONT, 8, "bold"),
        ).pack(anchor="w")
        tk.Label(
            shell,
            text="编辑快捷键映射" if shortcut else "创建快捷键映射",
            bg=IVORY,
            fg=ROYAL_INK,
            font=(BODY_FONT, 17, "bold"),
        ).pack(anchor="w", pady=(3, 20))

        self._form_label(shell, "功能名称")
        name_entry = tk.Entry(
            shell,
            textvariable=name_var,
            bg=PAPER,
            fg=INK,
            relief="solid",
            bd=1,
            highlightthickness=0,
            font=(BODY_FONT, 10),
        )
        name_entry.pack(fill="x", ipady=8, pady=(5, 14))

        fields = tk.Frame(shell, bg=IVORY)
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1)
        fields.grid_columnconfigure(1, weight=1)
        self._editor_field(fields, "组合键", combo_var, 0)
        self._editor_field(fields, "点击坐标", pos_var, 1)

        hint_var = tk.StringVar(value="填写名称后，点击“录入组合键”再按下按键。")
        tk.Label(
            shell,
            textvariable=hint_var,
            bg=IVORY,
            fg=MUTED,
            font=(BODY_FONT, 8),
        ).pack(anchor="w", pady=(12, 16))

        def update_combo() -> None:
            if state["recorded"]:
                combo_var.set(" + ".join(sorted(state["recorded"])))
            elif state["last_combo"]:
                combo_var.set(" + ".join(sorted(state["last_combo"])))

        def on_key(event) -> None:
            if not state["recording"]:
                return
            key_name = str(event.name).strip().lower()
            if not key_name:
                return
            if event.event_type == keyboard.KEY_DOWN:
                state["recorded"].add(key_name)
                state["last_combo"] = set(state["recorded"])
            elif event.event_type == keyboard.KEY_UP:
                state["recorded"].discard(key_name)
                if not state["recorded"] and state["last_combo"]:
                    state["recording"] = False
                    hint_var.set("组合键已记录，可以继续获取坐标。")
            try:
                self.after_idle(update_combo)
            except tk.TclError:
                return

        def reset_combo() -> None:
            state["recorded"].clear()
            state["last_combo"].clear()
            state["recording"] = True
            combo_var.set("等待录入…")
            hint_var.set("现在按下新的组合键。")

        def capture() -> None:
            hint_var.set("请在 0.4 秒内把鼠标移到目标位置…")

            def do_capture() -> None:
                try:
                    state["position"] = cursor_position()
                    pos_var.set(f"{state['position'][0]}, {state['position'][1]}")
                    hint_var.set("坐标已获取，可以保存。")
                except Exception as error:
                    hint_var.set(f"获取失败：{error}")

            window.after(400, do_capture)

        def close_editor() -> None:
            if self.editor_hook_handle is not None:
                try:
                    keyboard.unhook(self.editor_hook_handle)
                except Exception:
                    pass
                self.editor_hook_handle = None
            self.editor_open = False
            self._pressed_keys.clear()
            if window.winfo_exists():
                window.grab_release()
                window.destroy()

        def save() -> None:
            keys = normalize_keys(state["last_combo"])
            if not keys:
                messagebox.showwarning("缺少快捷键", "请先录入组合键。", parent=window)
                return
            if state["position"] is None:
                messagebox.showwarning("缺少坐标", "请先获取点击坐标。", parent=window)
                return
            name = name_var.get().strip() or "未命名"
            x, y = state["position"]
            if shortcut:
                self.store.modify(shortcut.combo, keys, x, y, name)
                self.log(f"修改映射：{shortcut.combo} → {'+'.join(keys)}")
            else:
                combo = self.store.add(keys, x, y, name)
                self.log(f"添加映射：{combo} → ({x}, {y})")
            self.refresh_shortcuts()
            self.set_status("映射已保存", SUCCESS)
            close_editor()

        buttons = ttk.Frame(shell, style="App.TFrame")
        buttons.pack(fill="x")
        ttk.Button(buttons, text="录入组合键", style="Quiet.TButton", command=reset_combo).pack(
            side="left"
        )
        ttk.Button(buttons, text="获取当前坐标", style="Quiet.TButton", command=capture).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(buttons, text="保存映射", style="Gold.TButton", command=save).pack(side="right")

        window.protocol("WM_DELETE_WINDOW", close_editor)
        name_entry.focus_set()
        if self.enable_hooks:
            try:
                self.editor_hook_handle = keyboard.hook(on_key)
            except Exception as error:
                hint_var.set(f"键盘监听不可用：{error}")

    @staticmethod
    def _form_label(parent: tk.Widget, text: str) -> None:
        tk.Label(
            parent,
            text=text,
            bg=IVORY,
            fg=MUTED,
            font=(BODY_FONT, 9),
        ).pack(anchor="w")

    @staticmethod
    def _editor_field(parent: tk.Widget, title: str, variable: tk.StringVar, column: int) -> None:
        frame = tk.Frame(parent, bg=IVORY)
        frame.grid(row=0, column=column, sticky="ew", padx=(0, 8) if column == 0 else (8, 0))
        tk.Label(frame, text=title, bg=IVORY, fg=MUTED, font=(BODY_FONT, 9)).pack(anchor="w")
        tk.Label(
            frame,
            textvariable=variable,
            bg=PAPER,
            fg=ROYAL_INK,
            relief="solid",
            bd=1,
            anchor="w",
            padx=10,
            pady=10,
            font=(UTILITY_FONT, 9, "bold"),
        ).pack(fill="x", pady=(5, 0))

    def delete_selected(self) -> None:
        combo = self.selected_combo()
        if not combo:
            self.set_status("请先选择一条映射", BRASS)
            return
        if messagebox.askyesno("删除映射", f"确定删除 {combo} 吗？", parent=self):
            self.store.delete(combo)
            self.refresh_shortcuts()
            self.log(f"删除映射：{combo}")
            self.set_status("映射已删除", DANGER)

    def clear_all(self) -> None:
        if messagebox.askyesno("清空映射", "确定清空当前配置中的全部映射吗？", parent=self):
            self.store.clear()
            self.refresh_shortcuts()
            self.log("清空当前配置")
            self.set_status("当前配置已清空", DANGER)

    def restore_defaults(self) -> None:
        if messagebox.askyesno("恢复默认", "用 IWasKing 默认映射覆盖当前配置吗？", parent=self):
            self.store.restore_factory_defaults()
            self.refresh_shortcuts()
            self.log("恢复默认映射")
            self.set_status("默认映射已恢复", SUCCESS)

    def create_profile(self) -> None:
        name = simpledialog.askstring("新建配置", "配置名称：", parent=self)
        if name is None:
            return
        try:
            created = self.store.create_profile(name)
        except ValueError as error:
            messagebox.showwarning("无法新建", str(error), parent=self)
            return
        if not created:
            messagebox.showwarning("无法新建", "同名配置已经存在。", parent=self)
            return
        self.refresh_all()
        self.log(f"新建配置：{self.store.current_name}")
        self.set_status("新配置已创建", SUCCESS)

    def delete_profile(self) -> None:
        current = self.store.current_name
        if len(self.store.profile_names()) <= 1:
            messagebox.showwarning("无法删除", "至少需要保留一个配置。", parent=self)
            return
        if messagebox.askyesno("删除配置", f"确定删除“{current}”吗？", parent=self):
            self.store.delete_profile(current)
            self.refresh_all()
            self.log(f"删除配置：{current}")
            self.set_status("配置已删除", DANGER)

    def set_default_profile(self) -> None:
        if self.store.set_default(self.store.current_name):
            self.log(f"默认配置：{self.store.current_name}")
            self.set_status("已设为默认配置", SUCCESS)

    def _start_keyboard_hook(self) -> None:
        try:
            self.hook_handle = keyboard.hook(self._on_key_event)
        except Exception as error:
            self.log(f"键盘监听启动失败：{error}")
            messagebox.showwarning(
                "快捷键监听不可用",
                f"键盘监听启动失败，快捷键暂不可用。\n{error}",
                parent=self,
            )

    def _on_key_event(self, event) -> None:
        if self.editor_open:
            return
        try:
            key_name = str(event.name).strip().lower()
            if event.event_type == keyboard.KEY_DOWN:
                self._pressed_keys.add(key_name)
                combo = "+".join(sorted(self._pressed_keys))
                if combo in self.store.shortcuts:
                    self.after_idle(self._schedule_combo, combo)
            elif event.event_type == keyboard.KEY_UP:
                self._pressed_keys.discard(key_name)
        except Exception:
            return

    def _schedule_combo(self, combo: str) -> None:
        if self._pending_trigger_id is not None:
            try:
                self.after_cancel(self._pending_trigger_id)
            except tk.TclError:
                pass
        self._pending_combo = combo
        self._pending_trigger_id = self.after(200, self._fire_pending_combo)

    def _fire_pending_combo(self) -> None:
        self._pending_trigger_id = None
        combo = self._pending_combo
        if combo is None:
            return
        now = time.time()
        if combo == self._last_triggered_combo and now - self._last_trigger_time < 0.3:
            return
        self._last_triggered_combo = combo
        self._last_trigger_time = now
        shortcut = self.store.shortcuts.get(combo)
        if shortcut is not None:
            self._execute_click(shortcut)

    def _execute_click(self, shortcut: Shortcut) -> None:
        try:
            click_at(shortcut.x, shortcut.y)
            self.log(
                f"触发 [{self.store.current_name}] {shortcut.combo} "
                f"({shortcut.name}) → ({shortcut.x}, {shortcut.y})"
            )
            self.set_status(f"TRIGGER · {shortcut.combo} → {shortcut.x},{shortcut.y}", BRASS)
        except Exception as error:
            self.log(f"点击失败：{error}")
            self.set_status(f"点击失败：{error}", DANGER)

    def _schedule_auto_switch(self) -> None:
        self._auto_timer_id = self.after(600, self._auto_switch_tick)

    def _auto_switch_tick(self) -> None:
        try:
            if not self.editor_open and self.store.auto_switch_if_needed():
                self.refresh_all()
                self.log(f"自动切换：{self.store.current_name}")
                self.set_status(f"AUTO PROFILE · {self.store.current_name}", SUCCESS)
        except Exception as error:
            self.log(f"自动切换检查失败：{error}")
        finally:
            try:
                self._schedule_auto_switch()
            except tk.TclError:
                pass

    def set_status(self, text: str, color: str) -> None:
        self.status_var.set(text)
        self.status_dot.configure(fg=color)

    def log(self, message: str) -> None:
        stamp = time.strftime("%H:%M:%S")
        line = f"[{stamp}] {message}"
        self.log_lines.append(line)
        self.log_lines = self.log_lines[-500:]
        if self.log_text is not None and self.log_text.winfo_exists():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", line + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")

    def show_log(self) -> None:
        if self.log_window is not None and self.log_window.winfo_exists():
            self.log_window.lift()
            return
        window = tk.Toplevel(self)
        window.title("IWasKing · 运行日志")
        window.geometry("760x470")
        window.configure(bg=IVORY)
        window.transient(self)
        header = tk.Frame(window, bg=ROYAL_INK, padx=22, pady=16)
        header.pack(fill="x")
        tk.Label(
            header,
            text="RUNTIME LOG",
            bg=ROYAL_INK,
            fg=BRASS,
            font=(UTILITY_FONT, 8, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="运行日志",
            bg=ROYAL_INK,
            fg=PAPER,
            font=(BODY_FONT, 15, "bold"),
        ).pack(anchor="w")
        text = scrolledtext.ScrolledText(
            window,
            bg=ROYAL_DEEP,
            fg="#E8E2D5",
            insertbackground=BRASS,
            relief="flat",
            font=(UTILITY_FONT, 9),
            padx=16,
            pady=14,
        )
        text.pack(fill="both", expand=True, padx=18, pady=18)
        text.insert("1.0", "\n".join(self.log_lines))
        text.configure(state="disabled")
        self.log_window = window
        self.log_text = text

        def close() -> None:
            self.log_window = None
            self.log_text = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", close)

    def show_about(self) -> None:
        window = tk.Toplevel(self)
        window.title("关于 IWasKing MouseClick")
        window.geometry("520x440")
        window.resizable(False, False)
        window.configure(bg=IVORY)
        window.transient(self)
        window.grab_set()

        card = tk.Frame(window, bg=ROYAL_INK, padx=38, pady=32)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        crown = tk.Canvas(card, width=110, height=58, bg=ROYAL_INK, highlightthickness=0)
        crown.pack(anchor="w")
        crown.create_line(5, 42, 25, 20, 52, 40, 78, 13, 104, 42, fill=BRASS, width=2)
        crown.create_line(5, 42, 104, 42, fill=BRASS_LIGHT)
        for x, y in ((25, 20), (78, 13), (104, 42)):
            crown.create_oval(x - 3, y - 3, x + 3, y + 3, fill=BRASS, outline=ROYAL_INK)
        tk.Label(
            card,
            text=APP_NAME,
            bg=ROYAL_INK,
            fg=PAPER,
            font=(DISPLAY_FONT, 24, "bold"),
        ).pack(anchor="w", pady=(8, 0))
        tk.Label(
            card,
            text=f"{APP_SUBTITLE}  /  VERSION {APP_VERSION}",
            bg=ROYAL_INK,
            fg=BRASS,
            font=(UTILITY_FONT, 8, "bold"),
        ).pack(anchor="w", pady=(4, 24))
        tk.Label(
            card,
            text="把常用快捷键映射为屏幕坐标点击，\n为演示、批注和桌面工具提供更快的操作路径。",
            bg=ROYAL_INK,
            fg="#D8D9E0",
            justify="left",
            font=(BODY_FONT, 10),
        ).pack(anchor="w")
        tk.Frame(card, bg=ROYAL_SOFT, height=1).pack(fill="x", pady=26)
        tk.Label(
            card,
            text="DESIGNED & BUILT BY",
            bg=ROYAL_INK,
            fg="#8E96AD",
            font=(UTILITY_FONT, 7, "bold"),
        ).pack(anchor="w")
        tk.Label(
            card,
            text=AUTHOR,
            bg=ROYAL_INK,
            fg=BRASS_LIGHT,
            font=(DISPLAY_FONT, 16, "bold"),
        ).pack(anchor="w", pady=(4, 0))

    def on_focus_out(self, _event=None) -> None:
        try:
            if self.focus_get() is None:
                self._pressed_keys.clear()
        except Exception:
            self._pressed_keys.clear()

    def on_closing(self) -> None:
        for timer_id in (self._pending_trigger_id, self._auto_timer_id):
            if timer_id is not None:
                try:
                    self.after_cancel(timer_id)
                except tk.TclError:
                    pass
        if self.enable_hooks:
            try:
                keyboard.unhook_all()
            except Exception:
                pass
        self.destroy()
