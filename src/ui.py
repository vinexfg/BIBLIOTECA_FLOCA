import os
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import tkinter.font as tkfont

import config as cfg
from dates import parse_date, format_date, calc_days, is_expired, calc_duration
from storage import read_records, write_records
from validators import validate_cpf

# ── Paleta ──────────────────────────────────────────────────────────────────
BG            = "#f3f6f9"
SURFACE       = "#ffffff"
BORDER        = "#e2e8f0"
BORDER_STRONG = "#cbd5e1"
HDR_BG        = "#0b2a22"
HDR_FG        = "#e8f6f2"
HDR_BTN       = "#15463a"
HDR_BTN_BD    = "#215c4c"
ACCENT        = "#0f766e"
ACCENT_H      = "#0d9488"
ACCENT_L      = "#e7f4f1"
BTN_BLUE      = "#1d4ed8"
BTN_BLUE_H    = "#1e40af"
BTN_RED       = "#dc2626"
BTN_RED_H     = "#b91c1c"
BTN_RED_BD    = "#f0b4b4"
BTN_GRAY      = "#64748b"
BTN_GRAY_H    = "#475569"
SUCCESS_FG    = "#15803d"
DANGER_FG     = "#b91c1c"
TEXT          = "#0f172a"
TEXT2         = "#64748b"
TEXT3         = "#334155"
PLACEHOLDER   = "#9aa8b8"
ROW_ALT       = "#fafbfd"
TH_BG         = "#f8fafc"
TH_FG         = "#475569"
SHADOW        = "#e6ebf2"
FLASH_OK      = "#d1fae5"
ROW_HOVER     = "#eef6f4"
PILL_BG       = "#4a1a1a"
PILL_FG       = "#fecaca"
STATUS_FG     = "#64748b"

CHIP_TOTAL_FG = TEXT;      CHIP_TOTAL_BD = BORDER_STRONG
CHIP_OPEN_FG  = BTN_BLUE;  CHIP_OPEN_BD  = "#3b82f6"
CHIP_EXP_FG   = BTN_RED;   CHIP_EXP_BD   = "#ef4444"
CHIP_DONE_FG  = SUCCESS_FG; CHIP_DONE_BD = "#22c55e"

_COL_LABELS = {
    "nome":      "Nome",
    "cpf":       "CPF",
    "telefone":  "Telefone",
    "livro":     "Livro",
    "data":      "Empréstimo",
    "devolucao": "Devolução",
    "dias":      "Dias",
    "status":    "Situação",
}


def _darken(hex_color, factor=0.85):
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    return f"#{int(r*factor):02x}{int(g*factor):02x}{int(b*factor):02x}"


def _round_rect(canvas, x1, y1, x2, y2, r, **kw):
    pts = [x1+r,y1, x2-r,y1, x2,y1, x2,y1+r,
           x2,y2-r, x2,y2, x2-r,y2, x1+r,y2,
           x1,y2,   x1,y2-r, x1,y1+r, x1,y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


# ── Widgets ──────────────────────────────────────────────────────────────────

class Tooltip:
    """Tooltip simples que aparece ao passar o mouse."""
    def __init__(self, widget, text):
        self._w    = widget
        self._text = text
        self._tip  = None
        widget.bind("<Enter>",       self._show, add=True)
        widget.bind("<Leave>",       self._hide, add=True)
        widget.bind("<ButtonPress>", self._hide, add=True)

    def _show(self, _=None):
        self._hide()
        x = self._w.winfo_rootx() + 8
        y = self._w.winfo_rooty() + self._w.winfo_height() + 6
        tw = tk.Toplevel(self._w)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tk.Label(tw, text=self._text, bg=TEXT, fg="#f8fafc",
                 font=("Segoe UI", 8), padx=10, pady=5,
                 relief="flat").pack()
        self._tip = tw

    def _hide(self, _=None):
        if self._tip:
            try: self._tip.destroy()
            except Exception: pass
            self._tip = None


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None,
                 bg=ACCENT, fg="white", hover_bg=None, hover_fg=None,
                 border=None, radius=8, font_spec=("Segoe UI", 10),
                 pad_x=14, pad_y=7, **kw):
        self._bg       = bg
        self._hover    = hover_bg or _darken(bg, 0.9)
        self._fg       = fg
        self._hover_fg = hover_fg or fg
        self._border   = border
        self._r        = radius
        self._cmd      = command
        self._text     = text
        self._cur      = bg
        self._cur_fg   = fg

        fnt = tkfont.Font(family=font_spec[0], size=font_spec[1],
                          weight=font_spec[2] if len(font_spec) > 2 else "normal")
        w = fnt.measure(text) + pad_x * 2
        h = fnt.metrics("linespace") + pad_y * 2
        kw.setdefault("width",  w)
        kw.setdefault("height", h)

        super().__init__(parent, highlightthickness=0, bd=0, cursor="hand2", **kw)
        self._fnt = fnt
        self._draw(bg, fg)

        self.bind("<Configure>",       lambda e: self._draw(self._cur, self._cur_fg))
        self.bind("<Enter>",           lambda e: self._draw(self._hover, self._hover_fg))
        self.bind("<Leave>",           lambda e: self._draw(self._bg, self._fg))
        self.bind("<Button-1>",        lambda e: self._draw(_darken(self._hover, 0.92),
                                                            self._hover_fg))
        self.bind("<ButtonRelease-1>", lambda e: self._release())

    def _draw(self, color, fg=None):
        self._cur    = color
        self._cur_fg = fg or self._fg
        self.delete("all")
        w = max(self.winfo_width(),  1)
        h = max(self.winfo_height(), 1)
        _round_rect(self, 0, 0, w, h, self._r, fill=color,
                    outline=self._border or "", width=1)
        self.create_text(w // 2, h // 2, text=self._text,
                         fill=self._cur_fg, font=self._fnt, anchor="center")

    def _release(self):
        self._draw(self._hover, self._hover_fg)
        if self._cmd:
            self._cmd()

    def configure(self, **kw):
        changed = False
        if "text"    in kw: self._text = kw.pop("text");    changed = True
        if "command" in kw: self._cmd  = kw.pop("command")
        if "bg"      in kw:
            self._bg  = kw.pop("bg")
            self._cur = self._bg
            changed   = True
        if "fg" in kw:
            self._fg = kw.pop("fg")
            changed  = True
        super().configure(**kw)
        if changed:
            self._draw(self._cur, self._fg)

    config = configure


class FilterTab(tk.Canvas):
    """Botão de filtro em estilo pill — ativo ou inativo."""
    def __init__(self, parent, text, command, **kw):
        fnt = tkfont.Font(family="Segoe UI", size=9)
        w   = fnt.measure(text) + 28
        kw.setdefault("width", w)
        kw.setdefault("height", 30)
        super().__init__(parent, highlightthickness=0, bd=0,
                         cursor="hand2", **kw)
        self._text     = text
        self._fnt      = fnt
        self._cmd      = command
        self._active   = False
        self._hovering = False
        self._draw()
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Button-1>",  lambda e: self._cmd())
        self.bind("<Enter>",     lambda e: self._hover(True))
        self.bind("<Leave>",     lambda e: self._hover(False))

    def _hover(self, v):
        self._hovering = v
        self._draw()

    def _draw(self):
        self.delete("all")
        w = max(self.winfo_width(),  1)
        h = max(self.winfo_height(), 1)
        if self._active:
            _round_rect(self, 0, 0, w, h, 7, fill=ACCENT, outline="")
            fg = "white"
        else:
            _round_rect(self, 0, 0, w, h, 7,
                        fill=SURFACE if not self._hovering else "#f1f5f9",
                        outline=BORDER, width=1)
            fg = TEXT3 if self._hovering else TEXT2
        self.create_text(w // 2, h // 2, text=self._text,
                         fill=fg, font=self._fnt)

    def set_active(self, v):
        self._active = v
        self._draw()


class FocusEntry(tk.Frame):
    """Campo de texto com borda de 1px que ganha destaque no foco."""

    def __init__(self, parent, textvariable=None, width=None,
                 placeholder="", **kw):
        super().__init__(parent, bg=BORDER)
        self._var = textvariable
        self._ph  = None

        mid = tk.Frame(self, bg=SURFACE)
        mid.pack(fill="both", expand=True, padx=1, pady=1)

        ekw = dict(font=("Segoe UI", 10), bd=0, relief="flat",
                   bg=SURFACE, fg=TEXT, insertbackground=ACCENT,
                   highlightthickness=0,
                   selectbackground=ACCENT, selectforeground="white")
        if textvariable: ekw["textvariable"] = textvariable
        if width:        ekw["width"] = width
        self._e = tk.Entry(mid, **ekw)
        self._e.pack(fill="both", expand=True, padx=8, pady=6)

        if placeholder:
            self._ph = tk.Label(mid, text=placeholder, bg=SURFACE,
                                fg=PLACEHOLDER, font=("Segoe UI", 10), anchor="w")
            self._ph.bind("<Button-1>", lambda e: self._e.focus_set())
            self._e.bind("<KeyRelease>", lambda e: self._sync_placeholder(), add=True)
            if textvariable:
                textvariable.trace_add("write", lambda *_: self._sync_placeholder())

        self._e.bind("<FocusIn>",  self._on_focus_in,  add=True)
        self._e.bind("<FocusOut>", self._on_focus_out, add=True)
        self._sync_placeholder()

    def _on_focus_in(self, _=None):
        self.config(bg=ACCENT)
        self._sync_placeholder()

    def _on_focus_out(self, _=None):
        self.config(bg=BORDER)
        self._sync_placeholder()

    def _sync_placeholder(self, _=None):
        if not self._ph:
            return
        if self._e.get() or self.focus_get() is self._e:
            self._ph.place_forget()
        else:
            self._ph.place(x=8, rely=0.5, anchor="w")

    def bind(self, seq=None, func=None, add=None):
        if seq and seq.startswith("<"):
            return self._e.bind(seq, func, add)
        return super().bind(seq, func, add)

    def focus_set(self): self._e.focus_set()
    def get(self):       return self._e.get()


class RoundedCard(tk.Frame):
    _PAD = 14

    def __init__(self, parent, title="", meta="", radius=14, auto_height=False, **kw):
        super().__init__(parent, bg=BG)
        self._r          = radius
        self._th         = 46 if title else 0
        self._title_text = title.upper() if title else ""
        self._meta       = meta
        p                = self._PAD

        self._cv = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        self._cv.pack(fill="both", expand=True)

        self.inner = tk.Frame(self._cv, bg=SURFACE)
        self._iid  = self._cv.create_window(p, self._th + p, anchor="nw",
                                            window=self.inner)
        self._cv.bind("<Configure>", self._on_resize)
        if auto_height:
            self.after(120, self._fit_to_content)

    def _on_resize(self, _=None):
        w = self._cv.winfo_width()
        h = self._cv.winfo_height()
        if w < 4:
            return
        self._draw(w, h)

    def _draw(self, w, h):
        cv = self._cv
        cv.delete("bg")
        r  = self._r
        p  = self._PAD
        ww = w - 6
        hh = h - 6
        _round_rect(cv, 3, 4, w, h - 1, r, fill=SHADOW, outline="", tags="bg")
        _round_rect(cv, 0, 0, ww, hh, r, fill=SURFACE, outline="", tags="bg")

        if self._th:
            cv.create_line(p, self._th, ww - p, self._th, fill=BORDER, tags="bg")
            bar_h = 14
            bx    = p
            by    = (self._th - bar_h) // 2
            _round_rect(cv, bx, by, bx + 3, by + bar_h, 2,
                        fill=ACCENT, outline="", tags="bg")
            cv.create_text(bx + 12, self._th // 2, text=self._title_text,
                           fill=TEXT3, font=("Segoe UI", 9, "bold"),
                           anchor="w", tags="bg")
            if self._meta:
                cv.create_text(ww - p, self._th // 2, text=self._meta,
                               fill=TEXT2, font=("Segoe UI", 9),
                               anchor="e", tags="bg")

        _round_rect(cv, 0, 0, ww, hh, r, fill="", outline=BORDER,
                    width=1, tags="bg")
        cv.tag_raise(self._iid)
        cv.itemconfig(self._iid,
                      width=max(1, ww - p * 2),
                      height=max(1, hh - self._th - p * 2))

    def set_meta(self, texto):
        if texto == self._meta:
            return
        self._meta = texto
        w = self._cv.winfo_width()
        h = self._cv.winfo_height()
        if w > 4:
            self._draw(w, h)

    def _fit_to_content(self):
        self.inner.update_idletasks()
        rh = self.inner.winfo_reqheight()
        p  = self._PAD
        self._cv.configure(height=self._th + rh + p * 2 + 6)

    def rowconfigure(self, idx, **kw):    self.inner.rowconfigure(idx, **kw)
    def columnconfigure(self, idx, **kw): self.inner.columnconfigure(idx, **kw)


class StatChip(tk.Canvas):
    def __init__(self, parent, label, fg=TEXT, accent=ACCENT, **kw):
        kw.setdefault("width",  150)
        kw.setdefault("height", 58)
        super().__init__(parent, highlightthickness=0, bd=0, **kw)
        self._fg     = fg
        self._accent = accent
        self._label  = label.upper()
        self._value  = "—"
        self._draw()
        self.bind("<Configure>", lambda e: self._draw())

    def _draw(self):
        self.delete("all")
        w = max(self.winfo_width(),  150)
        h = max(self.winfo_height(), 58)
        _round_rect(self, 0, 0, w - 1, h - 1, 10,
                    fill=SURFACE, outline=BORDER, width=1)
        _round_rect(self, 0, 12, 3, h - 12, 2, fill=self._accent, outline="")
        self.create_text(16, h // 2 - 8, text=self._value, fill=self._fg,
                         font=("Segoe UI", 16, "bold"), anchor="w")
        self.create_text(16, h // 2 + 11, text=self._label, fill=TEXT2,
                         font=("Segoe UI", 8), anchor="w")

    def set_value(self, val):
        self._value = str(val)
        self._draw()


class HeaderPill(tk.Canvas):
    """Aviso compacto do cabeçalho (ex.: 2 em atraso)."""

    def __init__(self, parent, command=None, bg=PILL_BG, fg=PILL_FG, **kw):
        kw.setdefault("height", 28)
        kw.setdefault("width", 120)
        super().__init__(parent, highlightthickness=0, bd=0, bg=HDR_BG,
                         cursor="hand2", **kw)
        self._bg    = bg
        self._fg    = fg
        self._cmd   = command
        self._texto = ""
        self.bind("<Configure>", lambda e: self._draw())
        if command:
            self.bind("<Button-1>", lambda e: self._cmd())

    def _draw(self):
        self.delete("all")
        w = max(self.winfo_width(), 1)
        h = max(self.winfo_height(), 1)
        if not self._texto:
            return
        _round_rect(self, 0, 0, w - 1, h - 1, h // 2, fill=self._bg, outline="")
        self.create_oval(11, h // 2 - 3, 17, h // 2 + 3, fill=self._fg, outline="")
        self.create_text(24, h // 2, text=self._texto, fill=self._fg,
                         font=("Segoe UI", 9, "bold"), anchor="w")

    def set_text(self, texto):
        self._texto = texto
        fnt = tkfont.Font(family="Segoe UI", size=9, weight="bold")
        self.configure(width=fnt.measure(texto) + 38)
        self._draw()


# ── Aplicação ────────────────────────────────────────────────────────────────

class BibliotecaApp:
    def __init__(self, root):
        self.root          = root
        self.root.title("Biblioteca Floca")
        self.root.minsize(1040, 690)
        self.records       = read_records()
        self._sort_col     = None
        self._sort_reverse = False
        self._status_filter = "todos"
        self._row_tags     = {}
        self._hover_iid    = None

        self._setup_style()
        self._build_ui()
        self._bind_shortcuts()
        self._center_window()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._set_icon()
        self._set_initial_focus()
        self._load_tree()
        self._notify_expired()

    def _on_close(self):
        try:
            cfg.save_geometry(self.root.geometry())
        except Exception:
            pass
        self.root.destroy()

    def _center_window(self):
        import re
        geom = cfg.get_geometry()
        if geom and re.fullmatch(r"\d+x\d+[+-]\d+[+-]\d+", geom):
            try:
                self.root.geometry(geom)
                return
            except tk.TclError:
                pass
        self.root.update_idletasks()
        w, h = 1180, 820
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _set_icon(self):
        icon_path = os.path.normpath(
            os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "assets", "logo_floca.ico"))
        if os.path.exists(icon_path):
            try: self.root.iconbitmap(icon_path)
            except tk.TclError: pass

    # ── Estilos ─────────────────────────────────────────────────────────────

    def _setup_style(self):
        style = ttk.Style(self.root)
        try: style.theme_use("clam")
        except tk.TclError: pass

        self.root.configure(bg=BG)
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, font=("Segoe UI", 10), foreground=TEXT)
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        style.configure("Treeview",
                        font=("Segoe UI", 10), rowheight=36,
                        background=SURFACE, fieldbackground=SURFACE,
                        foreground=TEXT, borderwidth=0, relief="flat")
        style.configure("Treeview.Heading",
                        font=("Segoe UI", 9, "bold"),
                        background=TH_BG, foreground=TH_FG,
                        relief="flat", borderwidth=0, padding=(10, 11))
        style.map("Treeview",
                  background=[("selected", ACCENT_L)],
                  foreground=[("selected", ACCENT)])
        style.map("Treeview.Heading",
                  background=[("active", "#f1f5f9")],
                  foreground=[("active", ACCENT)])
        style.layout("Slim.Vertical.TScrollbar", [
            ("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
                ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"}),
            ]}),
        ])
        style.configure("Slim.Vertical.TScrollbar",
                        gripcount=0, background="#cbd5e1",
                        darkcolor="#cbd5e1", lightcolor="#cbd5e1",
                        troughcolor=SURFACE, bordercolor=SURFACE,
                        arrowcolor="#94a3b8", arrowsize=8,
                        width=8, borderwidth=0, relief="flat")
        style.map("Slim.Vertical.TScrollbar",
                  background=[("pressed", ACCENT), ("active", "#a7b4c4")])

    # ── Layout ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)
        self._build_header()

        body = tk.Frame(self.root, bg=BG)
        body.grid(row=1, column=0, sticky="nsew", padx=18, pady=14)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        self._build_form(body)
        self._build_tree(body)
        self._build_statsbar(body)

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=HDR_BG)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.columnconfigure(1, weight=1)

        left = tk.Frame(hdr, bg=HDR_BG)
        left.grid(row=0, column=0, sticky="w", padx=20, pady=11)

        logo_path = os.path.normpath(os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo_floca.png"))
        try:
            _img = tk.PhotoImage(file=logo_path)
            fator = max(1, _img.width() // 38)
            self._logo_img = _img.subsample(fator, fator)
            tk.Label(left, image=self._logo_img, bg=HDR_BG).pack(side="left", padx=(0, 12))
        except Exception:
            self._logo_img = None

        titles = tk.Frame(left, bg=HDR_BG)
        titles.pack(side="left")
        tk.Label(titles, text="BIBLIOTECA FLOCA", bg=HDR_BG, fg=HDR_FG,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(titles, text="Gestão de empréstimos", bg=HDR_BG, fg="#8fd0c0",
                 font=("Segoe UI", 9)).pack(anchor="w")

        right = tk.Frame(hdr, bg=HDR_BG)
        right.grid(row=0, column=2, sticky="e", padx=(0, 20), pady=11)

        self._pill_box = tk.Frame(right, bg=HDR_BG)
        self._pill_atraso = HeaderPill(self._pill_box,
                                       command=lambda: self._set_filter("expirado"))
        self._pill_atraso.pack()
        Tooltip(self._pill_atraso, "Ver os empréstimos em atraso")

        btn_cfg = [
            ("Recarregar",    self.reload_records, "F5"),
            ("Importar",      self._import,        None),
            ("Exportar",      self._export,        None),
            ("Configurações", self._open_config,   None),
        ]
        for label, cmd, shortcut in btn_cfg:
            b = RoundedButton(right, text=label, command=cmd,
                              bg=HDR_BTN, fg=HDR_FG, hover_bg=ACCENT_H,
                              hover_fg="white", border=HDR_BTN_BD,
                              radius=7, font_spec=("Segoe UI", 9),
                              pad_x=12, pad_y=6)
            b.pack(side="left", padx=(8, 0))
            if not hasattr(self, "_hdr_btn_ref"):
                self._hdr_btn_ref = b
            tip = f"{label} ({shortcut})" if shortcut else label
            Tooltip(b, tip)

        faixa = tk.Canvas(hdr, height=3, bd=0, highlightthickness=0, bg=ACCENT)
        faixa.grid(row=1, column=0, columnspan=3, sticky="ew")

        def _pinta_faixa(_=None):
            largura = faixa.winfo_width()
            faixa.delete("all")
            inicio, fim = (15, 118, 110), (94, 234, 212)
            for x in range(0, max(largura, 1), 3):
                t = x / max(largura - 1, 1)
                cor = "#%02x%02x%02x" % tuple(
                    int(a + (b - a) * t) for a, b in zip(inicio, fim))
                faixa.create_rectangle(x, 0, x + 3, 3, fill=cor, outline=cor)

        faixa.bind("<Configure>", _pinta_faixa)

    def _build_form(self, parent):
        card = RoundedCard(parent, title="Novo Empréstimo",
                           meta="Enter no campo Data adiciona", auto_height=True)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        for col in range(4):
            card.columnconfigure(col, weight=1)
        inn = card.inner

        # ── Linha 1: dados do empréstimo ────────────────────────────────
        self._lbl(inn, "Nome").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=(0, 4))
        self.nome_var   = tk.StringVar()
        self.nome_entry = FocusEntry(inn, textvariable=self.nome_var,
                                     placeholder="Quem está levando o livro")
        self.nome_entry.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        self._lbl(inn, "CPF").grid(row=0, column=1, sticky="w", padx=(0, 10), pady=(0, 4))
        self.cpf_var = tk.StringVar()
        self.cpf_var.trace_add("write", self._mask_cpf)
        self._cpf_entry = FocusEntry(inn, textvariable=self.cpf_var,
                                     placeholder="000.000.000-00")
        self._cpf_entry.grid(row=1, column=1, sticky="ew", padx=(0, 10))

        self._lbl(inn, "Telefone").grid(row=0, column=2, sticky="w", padx=(0, 10), pady=(0, 4))
        self.telefone_var = tk.StringVar()
        self.telefone_var.trace_add("write", self._mask_telefone)
        self._tel_entry = FocusEntry(inn, textvariable=self.telefone_var,
                                     placeholder="(00) 00000-0000")
        self._tel_entry.grid(row=1, column=2, sticky="ew", padx=(0, 10))

        self._lbl(inn, "Livro").grid(row=0, column=3, sticky="w", pady=(0, 4))
        self.livro_var = tk.StringVar()
        FocusEntry(inn, textvariable=self.livro_var,
                   placeholder="Título do livro").grid(row=1, column=3, sticky="ew")

        # ── Linha 2: data + ações ───────────────────────────────────────
        bottom = tk.Frame(inn, bg=SURFACE)
        bottom.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(12, 0))

        date_box = tk.Frame(bottom, bg=SURFACE)
        date_box.pack(side="left")
        self._lbl(date_box, "Data do empréstimo").pack(anchor="w", pady=(0, 4))

        date_row = tk.Frame(date_box, bg=SURFACE)
        date_row.pack(anchor="w")
        self.data_var = tk.StringVar(value=format_date(date.today()))
        self.data_var.trace_add("write", self._mask_data)
        self._data_entry = FocusEntry(date_row, textvariable=self.data_var, width=12)
        self._data_entry.pack(side="left")
        self._data_entry.bind("<Return>", lambda _: self.add_record())

        b_hoje = RoundedButton(date_row, text="Hoje", command=self._set_hoje,
                               bg=SURFACE, fg=ACCENT, hover_bg=ACCENT_L,
                               border="#bfe0d8",
                               radius=7, font_spec=("Segoe UI", 9),
                               pad_x=11, pad_y=6)
        b_hoje.pack(side="left", padx=(8, 0))
        Tooltip(b_hoje, "Usar a data de hoje")

        actions = tk.Frame(bottom, bg=SURFACE)
        actions.pack(side="right", anchor="s")

        b_limpar = RoundedButton(actions, text="Limpar campos",
                                 command=self._clear_inputs,
                                 bg=SURFACE, fg=TEXT2, hover_bg="#f1f5f9",
                                 hover_fg=TEXT3, border=BORDER,
                                 radius=7, font_spec=("Segoe UI", 9),
                                 pad_x=12, pad_y=6)
        b_limpar.pack(side="left", padx=(0, 8))
        Tooltip(b_limpar, "Limpar os campos do formulário")

        b_add = RoundedButton(actions, text="Adicionar empréstimo",
                              command=self.add_record,
                              bg=ACCENT, fg="white", hover_bg=ACCENT_H,
                              radius=8, font_spec=("Segoe UI", 10, "bold"),
                              pad_x=16, pad_y=7)
        b_add.pack(side="left")
        Tooltip(b_add, "Adicionar empréstimo (Enter no campo Data)")

    def _build_tree(self, parent):
        card = RoundedCard(parent, title="Empréstimos")
        self._card_lista = card
        card.grid(row=1, column=0, sticky="nsew")
        card.rowconfigure(1, weight=1)
        card.columnconfigure(0, weight=1)
        inn = card.inner

        # ── Barra de ferramentas da lista ───────────────────────────────
        toolbar = tk.Frame(inn, bg=SURFACE)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        filters = tk.Frame(toolbar, bg=SURFACE)
        filters.pack(side="left")

        self._filter_tabs: dict[str, FilterTab] = {}
        for label, key in [("Todos", "todos"), ("Em aberto", "aberto"),
                            ("Expirados", "expirado"), ("Devolvidos", "devolvido")]:
            tab = FilterTab(filters, text=label,
                            command=lambda k=key: self._set_filter(k),
                            bg=SURFACE)
            tab.pack(side="left", padx=(0, 6))
            self._filter_tabs[key] = tab
        self._filter_tabs["todos"].set_active(True)

        acoes = tk.Frame(toolbar, bg=SURFACE)
        acoes.pack(side="right")

        b_ren = RoundedButton(acoes, text="Renovar",
                              command=self.renew_loan,
                              bg=SURFACE, fg=ACCENT, hover_bg=ACCENT_L,
                              hover_fg=ACCENT_H, border="#bfe0d8",
                              radius=7, font_spec=("Segoe UI", 9),
                              pad_x=12, pad_y=6)
        b_ren.pack(side="right", padx=(0, 8))
        Tooltip(b_ren, "Renovar o empréstimo selecionado (+dias do prazo)")

        b_del = RoundedButton(acoes, text="Deletar",
                              command=self.delete_record,
                              bg=SURFACE, fg=BTN_RED, hover_bg="#fef2f2",
                              hover_fg=BTN_RED_H, border=BTN_RED_BD,
                              radius=7, font_spec=("Segoe UI", 9),
                              pad_x=12, pad_y=6)
        b_del.pack(side="right")
        Tooltip(b_del, "Deletar registro selecionado (Delete)")

        b_ret = RoundedButton(acoes, text="Marcar devolvido",
                              command=self.mark_returned,
                              bg=SURFACE, fg=BTN_BLUE, hover_bg="#eff6ff",
                              hover_fg=BTN_BLUE_H, border="#bfdbfe",
                              radius=7, font_spec=("Segoe UI", 9),
                              pad_x=12, pad_y=6)
        b_ret.pack(side="right", padx=(0, 8))
        Tooltip(b_ret, "Marcar registro selecionado como devolvido")

        busca = tk.Frame(toolbar, bg=SURFACE)
        busca.pack(side="left", fill="x", expand=True, padx=(14, 14))

        self.search_var    = tk.StringVar()
        self._search_entry = FocusEntry(
            busca, textvariable=self.search_var,
            placeholder="Buscar por nome, CPF, telefone ou livro")
        self._search_entry.pack(side="left", fill="x", expand=True)
        self._search_entry.bind("<KeyRelease>", self._on_search)

        b_clr = RoundedButton(busca, text="×", command=self.clear_search,
                              bg=SURFACE, fg=TEXT2, hover_bg="#f1f5f9",
                              hover_fg=TEXT, border=BORDER,
                              radius=7, font_spec=("Segoe UI", 11),
                              pad_x=10, pad_y=5)
        b_clr.pack(side="left", padx=(6, 0))
        Tooltip(b_clr, "Limpar busca (Esc)")

        # ── Treeview ─────────────────────────────────────────────────────
        columns = ("nome", "cpf", "telefone", "livro", "data",
                   "devolucao", "dias", "status")
        self.tree = ttk.Treeview(inn, columns=columns, show="headings",
                                 selectmode="browse")

        col_cfg = {
            "nome":      (190, "w"),
            "cpf":       (130, "w"),
            "telefone":  (140, "w"),
            "livro":     (190, "w"),
            "data":      (110, "center"),
            "devolucao": (110, "center"),
            "dias":      ( 55, "center"),
            "status":    (125, "center"),
        }
        for col, (width, anchor) in col_cfg.items():
            self.tree.heading(col, text=_COL_LABELS[col], anchor=anchor,
                              command=lambda c=col: self._sort_by_column(c))
            self.tree.column(col, width=width, anchor=anchor, minwidth=40,
                             stretch=(col in ("nome", "livro")))

        vsb = ttk.Scrollbar(inn, orient="vertical", style="Slim.Vertical.TScrollbar",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=1, column=0, sticky="nsew")
        vsb.grid(row=1, column=1, sticky="ns", padx=(4, 0))

        self.tree.tag_configure("expirado",  foreground=DANGER_FG,  background="#fef4f4")
        self.tree.tag_configure("devolvido", foreground=SUCCESS_FG, background="#f3fbf6")
        self.tree.tag_configure("odd",       background=SURFACE)
        self.tree.tag_configure("even",      background=ROW_ALT)
        self.tree.tag_configure("flash",     background=FLASH_OK)
        self.tree.tag_configure("hover",     background=ROW_HOVER)

        # ── Bindings na tabela ───────────────────────────────────────────
        self.tree.bind("<Double-1>", lambda e: self._edit_selected())
        self.tree.bind("<Button-3>", self._show_context_menu)
        self.tree.bind("<Delete>",   lambda e: self.delete_record())
        self.tree.bind("<Return>",   lambda e: self._edit_selected())
        self.tree.bind("<Motion>",   self._on_tree_motion)
        self.tree.bind("<Leave>",    lambda e: self._clear_hover())

        # ── Estado vazio ─────────────────────────────────────────────────
        self._empty_box = tk.Frame(inn, bg=SURFACE)
        tk.Label(self._empty_box, text="Nada por aqui ainda",
                 bg=SURFACE, fg=TEXT3, font=("Segoe UI", 12, "bold")).pack()
        self._empty_hint = tk.Label(
            self._empty_box, text="Cadastre o primeiro empréstimo no formulário acima.",
            bg=SURFACE, fg=TEXT2, font=("Segoe UI", 9))
        self._empty_hint.pack(pady=(6, 0))

    def _build_statsbar(self, parent):
        bar = tk.Frame(parent, bg=BG)
        bar.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        bar.columnconfigure(1, weight=1)

        chips = tk.Frame(bar, bg=BG)
        chips.grid(row=0, column=0, sticky="w")

        self.chip_total  = StatChip(chips, "Total", fg=CHIP_TOTAL_FG,
                                    accent=CHIP_TOTAL_BD)
        self.chip_aberto = StatChip(chips, "Em aberto", fg=CHIP_OPEN_FG,
                                    accent=CHIP_OPEN_BD)
        self.chip_expir  = StatChip(chips, "Expirados", fg=CHIP_EXP_FG,
                                    accent=CHIP_EXP_BD)
        self.chip_devolv = StatChip(chips, "Devolvidos", fg=CHIP_DONE_FG,
                                    accent=CHIP_DONE_BD)
        for chip in (self.chip_total, self.chip_aberto,
                     self.chip_expir, self.chip_devolv):
            chip.pack(side="left", padx=(0, 10))

        self._hint_lbl = tk.Label(
            bar, text="F5 recarrega  ·  Ctrl+F busca  ·  duplo clique edita",
            bg=BG, fg="#94a3b8", font=("Segoe UI", 9), anchor="w")
        self._hint_lbl.grid(row=0, column=1, sticky="w", padx=(14, 0))

        self._status_lbl = tk.Label(bar, text="", bg=BG, fg=STATUS_FG,
                                    font=("Segoe UI", 9), anchor="e")
        self._status_lbl.grid(row=0, column=2, sticky="e", padx=(12, 2))

    # ── Atalhos de teclado ───────────────────────────────────────────────────

    def _bind_shortcuts(self):
        self.root.bind("<Control-f>", lambda e: self._focus_search())
        self.root.bind("<Control-n>", lambda e: self._focus_form())
        self.root.bind("<Control-e>", lambda e: self._edit_selected())
        self.root.bind("<F5>",        lambda e: self.reload_records())
        self.root.bind("<Escape>",    lambda e: self.clear_search())

    def _focus_search(self):
        self._search_entry.focus_set()
        return "break"

    def _focus_form(self):
        self.nome_entry.focus_set()
        return "break"

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _lbl(self, parent, text):
        return tk.Label(parent, text=text.upper(), bg=SURFACE,
                        fg=TEXT2, font=("Segoe UI", 8, "bold"))

    def _set_initial_focus(self):
        def _focus():
            try: self.root.focus_force()
            except tk.TclError: pass
            self.nome_entry.focus_set()
        self.root.after(150, _focus)

    def _flash_status(self, texto):
        """Mostra uma confirmação curta no rodapé, sem abrir diálogo."""
        self._status_lbl.config(text=texto)
        self.root.after(5000, lambda: self._status_lbl.config(text="")
                        if self._status_lbl.cget("text") == texto else None)

    def _set_hoje(self):
        self.data_var.set(format_date(date.today()))
        self._data_entry.focus_set()

    def _flash_row(self, iid):
        if not self.tree.exists(iid):
            return
        original = self._row_tags.get(iid, self.tree.item(iid, "tags"))
        self.tree.item(iid, tags=("flash",))
        self.root.after(700, lambda: self._restore_tags(iid, original))

    def _restore_tags(self, iid, tags):
        if self.tree.exists(iid):
            self.tree.item(iid, tags=tags)

    # ── Realce da linha sob o cursor ─────────────────────────────────────────

    def _on_tree_motion(self, event):
        iid = self.tree.identify_row(event.y)
        if iid == self._hover_iid:
            return
        self._clear_hover()
        self._hover_iid = iid
        if iid:
            self.tree.item(iid, tags=tuple(self._row_tags.get(iid, ())) + ("hover",))

    def _clear_hover(self):
        if self._hover_iid and self.tree.exists(self._hover_iid):
            self.tree.item(self._hover_iid,
                           tags=self._row_tags.get(self._hover_iid, ()))
        self._hover_iid = None

    # ── Filtro de status ─────────────────────────────────────────────────────

    def _set_filter(self, key):
        self._status_filter = key
        for k, tab in self._filter_tabs.items():
            tab.set_active(k == key)
        self._load_tree()

    # ── Menu de contexto ─────────────────────────────────────────────────────

    def _show_context_menu(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        self.tree.selection_set(iid)
        menu = tk.Menu(self.root, tearoff=0, font=("Segoe UI", 9))
        menu.add_command(label="Editar",            command=self._edit_selected)
        menu.add_command(label="Marcar devolvido",  command=self.mark_returned)
        menu.add_separator()
        menu.add_command(label="Deletar",           command=self.delete_record)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    # ── Edição de registro ───────────────────────────────────────────────────

    def _edit_selected(self):
        sel = self.tree.selection()
        if sel:
            self._edit_record(int(sel[0]))

    def _edit_record(self, idx):
        if not (0 <= idx < len(self.records)):
            return
        rec = self.records[idx]

        dlg = tk.Toplevel(self.root)
        dlg.title("Editar Empréstimo")
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.update_idletasks()
        pw = self.root.winfo_x() + (self.root.winfo_width()  - 470) // 2
        ph = self.root.winfo_y() + (self.root.winfo_height() - 370) // 2
        dlg.geometry(f"470x370+{pw}+{ph}")

        frm = tk.Frame(dlg, bg=BG, padx=24, pady=22)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(0, weight=1)
        frm.columnconfigure(1, weight=1)

        def lbl(text):
            return tk.Label(frm, text=text.upper(), bg=BG, fg=TEXT2,
                            font=("Segoe UI", 8, "bold"))

        nome_var  = tk.StringVar(value=rec["nome"])
        cpf_var   = tk.StringVar(value=rec["cpf"])
        tel_var   = tk.StringVar(value=rec.get("telefone", ""))
        livro_var = tk.StringVar(value=rec["livro"])
        data_var  = tk.StringVar(value=rec.get("data_emprestimo", ""))

        lbl("Nome").grid(row=0, column=0, sticky="w", pady=(0, 4))
        FocusEntry(frm, textvariable=nome_var).grid(
            row=1, column=0, sticky="ew", padx=(0, 10), pady=(0, 12))

        lbl("CPF").grid(row=0, column=1, sticky="w", pady=(0, 4))
        FocusEntry(frm, textvariable=cpf_var).grid(
            row=1, column=1, sticky="ew", pady=(0, 12))

        lbl("Telefone").grid(row=2, column=0, sticky="w", pady=(0, 4))
        FocusEntry(frm, textvariable=tel_var).grid(
            row=3, column=0, sticky="ew", padx=(0, 10), pady=(0, 12))

        lbl("Livro").grid(row=2, column=1, sticky="w", pady=(0, 4))
        FocusEntry(frm, textvariable=livro_var).grid(
            row=3, column=1, sticky="ew", pady=(0, 12))

        lbl("Data (DD/MM/AAAA)").grid(row=4, column=0, sticky="w", pady=(0, 4))
        FocusEntry(frm, textvariable=data_var, width=14).grid(
            row=5, column=0, sticky="w", pady=(0, 12))

        dev_var = tk.BooleanVar(value=bool(rec.get("devolvido")))
        dev_chk = tk.Checkbutton(frm, text="Devolvido", variable=dev_var,
                                 bg=BG, fg=TEXT, font=("Segoe UI", 9),
                                 selectcolor=SURFACE, activebackground=BG,
                                 cursor="hand2")
        dev_chk.grid(row=5, column=1, sticky="w", pady=(0, 12))

        def _save():
            nome     = nome_var.get().strip()
            cpf      = cpf_var.get().strip()
            telefone = tel_var.get().strip()
            livro    = livro_var.get().strip()
            data_emp = data_var.get().strip()
            if not all([nome, cpf, telefone, livro, data_emp]):
                messagebox.showerror("Erro", "Preencha todos os campos.", parent=dlg)
                return
            if not validate_cpf(cpf):
                messagebox.showerror("Erro", "CPF inválido.", parent=dlg)
                return
            try:
                data_emp = format_date(parse_date(data_emp))
            except ValueError:
                messagebox.showerror("Erro", "Data inválida. Use DD/MM/AAAA.", parent=dlg)
                return
            anteriores = {chave: rec[chave] for chave in
                          ("nome", "cpf", "telefone", "livro", "data_emprestimo")}
            rec["nome"]            = nome
            rec["cpf"]             = cpf
            rec["telefone"]        = telefone
            rec["livro"]           = livro
            rec["data_emprestimo"] = data_emp
            rec["devolvido"] = bool(dev_var.get())
            if rec["devolvido"]:
                if not rec.get("data_devolucao"):
                    rec["data_devolucao"] = format_date(date.today())
            else:
                rec["data_devolucao"] = ""
            if not self._persistir():
                rec.update(anteriores)
                return
            dlg.destroy()
            self._load_tree()
            self._flash_status("Alterações salvas.")

        tk.Frame(frm, bg=BORDER, height=1).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(2, 14))
        RoundedButton(frm, text="Salvar alterações", command=_save,
                      bg=ACCENT, fg="white", hover_bg=ACCENT_H).grid(
            row=7, column=0, columnspan=2, sticky="ew")
        dlg.wait_window()

    # ── Máscaras ─────────────────────────────────────────────────────────────

    @staticmethod
    def _cursor_after_set(entry_widget, var, new_val, old_val):
        """Aplica var.set(new_val) preservando a posição lógica do cursor."""
        if new_val == old_val:
            return
        e = entry_widget._e
        try:
            pos = e.index(tk.INSERT)
            # Conta dígitos antes do cursor no valor atual
            n = sum(1 for c in old_val[:pos] if c.isdigit())
        except Exception:
            n = len(new_val)
        var.set(new_val)
        # Encontra posição em new_val com o mesmo número de dígitos antes
        count, new_pos = 0, len(new_val)
        for i, c in enumerate(new_val):
            if count == n:
                new_pos = i
                break
            if c.isdigit():
                count += 1
        try:
            e.icursor(new_pos)
        except Exception:
            pass

    def _mask_cpf(self, *_):
        old = self.cpf_var.get()
        raw = "".join(c for c in old if c.isdigit())[:11]
        if len(raw) <= 3:   m = raw
        elif len(raw) <= 6: m = f"{raw[:3]}.{raw[3:]}"
        elif len(raw) <= 9: m = f"{raw[:3]}.{raw[3:6]}.{raw[6:]}"
        else:               m = f"{raw[:3]}.{raw[3:6]}.{raw[6:9]}-{raw[9:]}"
        self._cursor_after_set(self._cpf_entry, self.cpf_var, m, old)

    def _mask_telefone(self, *_):
        old = self.telefone_var.get()
        raw = "".join(c for c in old if c.isdigit())[:11]
        if len(raw) <= 2:    m = raw
        elif len(raw) <= 7:  m = f"({raw[:2]}) {raw[2:]}"
        elif len(raw) <= 10: m = f"({raw[:2]}) {raw[2:6]}-{raw[6:]}"
        else:                m = f"({raw[:2]}) {raw[2:7]}-{raw[7:]}"
        self._cursor_after_set(self._tel_entry, self.telefone_var, m, old)

    def _mask_data(self, *_):
        old = self.data_var.get()
        raw = "".join(c for c in old if c.isdigit())[:8]
        if len(raw) <= 2:   m = raw
        elif len(raw) <= 4: m = f"{raw[:2]}/{raw[2:]}"
        else:               m = f"{raw[:2]}/{raw[2:4]}/{raw[4:]}"
        self._cursor_after_set(self._data_entry, self.data_var, m, old)

    # ── Ordenação com seta ────────────────────────────────────────────────────

    def _sort_by_column(self, col):
        for c, lbl in _COL_LABELS.items():
            self.tree.heading(c, text=lbl)

        self._sort_reverse = (not self._sort_reverse) if self._sort_col == col else False
        self._sort_col = col

        key_map = {
            "nome":      lambda r: r.get("nome",  "").lower(),
            "cpf":       lambda r: r.get("cpf",   ""),
            "telefone":  lambda r: r.get("telefone", ""),
            "livro":     lambda r: r.get("livro", "").lower(),
            "data":      lambda r: self._date_key(r.get("data_emprestimo", "")),
            "devolucao": lambda r: self._date_key(r.get("data_devolucao",  "")),
            "dias":      self._days_key,
            "status":    self._status_key,
        }
        self.records.sort(key=key_map.get(col, lambda r: ""), reverse=self._sort_reverse)

        arrow = " ↑" if not self._sort_reverse else " ↓"
        self.tree.heading(col, text=_COL_LABELS[col] + arrow,
                          anchor=self.tree.column(col, "anchor"))
        self._load_tree()

    def _date_key(self, s):
        try:    return parse_date(s).isoformat()
        except: return ""

    def _days_key(self, rec):
        try:
            ld = parse_date(rec["data_emprestimo"])
            if rec.get("devolvido") and rec.get("data_devolucao"):
                return calc_duration(ld, parse_date(rec["data_devolucao"]))
            return calc_days(ld)
        except: return -1

    def _status_key(self, rec):
        if rec.get("devolvido"): return "2"
        try: return "0" if is_expired(parse_date(rec["data_emprestimo"])) else "1"
        except: return "3"

    # ── Tabela ───────────────────────────────────────────────────────────────

    def _load_tree(self):
        self._hover_iid = None
        self.tree.delete(*self.tree.get_children())
        self._row_tags = {}

        for posicao, (idx, rec) in enumerate(self._filtered_records()):
            try:
                ld  = parse_date(rec["data_emprestimo"])
                dev = rec.get("devolvido")
                days = (calc_duration(ld, parse_date(rec["data_devolucao"]))
                        if dev and rec.get("data_devolucao") else calc_days(ld))
                status   = "Devolvido" if dev else ("Expirado" if is_expired(ld) else "Em aberto")
                date_str = format_date(ld)
            except ValueError:
                days, status, date_str = "-", "Data inválida", rec["data_emprestimo"]

            dev_str = "—"
            if rec.get("data_devolucao") and status != "Data inválida":
                try:    dev_str = format_date(parse_date(rec["data_devolucao"]))
                except: dev_str = rec.get("data_devolucao") or "—"

            tags = ("even" if posicao % 2 == 0 else "odd",)
            if status == "Expirado":    tags = ("expirado",)
            elif status == "Devolvido": tags = ("devolvido",)

            rotulo = status if status == "Data inválida" else f"● {status}"
            self._row_tags[str(idx)] = tags
            self.tree.insert("", "end", iid=str(idx),
                             values=(rec["nome"], rec["cpf"],
                                     rec.get("telefone", ""), rec["livro"],
                                     date_str, dev_str, days, rotulo),
                             tags=tags)

        # Estado vazio
        if self.tree.get_children():
            self._empty_box.place_forget()
        else:
            filtrando = bool(self.search_var.get().strip()) or self._status_filter != "todos"
            self._empty_hint.config(
                text="Ajuste a busca ou o filtro de situação."
                if filtrando else
                "Cadastre o primeiro empréstimo no formulário acima.")
            self._empty_box.place(relx=0.5, rely=0.5, anchor="center")

        self._update_stats()

    def _update_stats(self):
        total = len(self.records)
        aberto = expirados = 0
        for rec in self.records:
            if rec.get("devolvido"):
                continue
            aberto += 1
            try:
                if is_expired(parse_date(rec["data_emprestimo"])):
                    expirados += 1
            except ValueError:
                pass
        devolvidos = sum(1 for rec in self.records if rec.get("devolvido"))
        self.chip_total.set_value(total)
        self.chip_aberto.set_value(aberto)
        self.chip_expir.set_value(expirados)
        self.chip_devolv.set_value(devolvidos)

        if expirados > 0:
            self._pill_atraso.set_text(f"{expirados} em atraso")
            if not self._pill_box.winfo_ismapped():
                self._pill_box.pack(side="left", padx=(0, 12),
                                    before=getattr(self, "_hdr_btn_ref", None))
        else:
            self._pill_box.pack_forget()

        visiveis = len(self.tree.get_children())
        self._card_lista.set_meta(
            f"{visiveis} de {total} {'empréstimo' if total == 1 else 'empréstimos'}")

    # ── Notificação de expirados ──────────────────────────────────────────────

    def _notify_expired(self):
        """Avisa no rodapé (sem janela bloqueante) quando há atrasos."""
        expired = [r for r in self.records
                   if not r.get("devolvido") and self._is_expired_safe(r)]
        if not expired:
            return
        n = len(expired)
        self._flash_status(
            f"{n} empréstimo{'s' if n != 1 else ''} em atraso — clique no aviso do topo.")

    def _is_expired_safe(self, rec):
        try:    return is_expired(parse_date(rec["data_emprestimo"]))
        except: return False

    # ── Gravação ─────────────────────────────────────────────────────────────

    def _persistir(self):
        """Grava no CSV; se o arquivo estiver travado, avisa sem derrubar o app."""
        try:
            write_records(self.records)
            return True
        except OSError as exc:
            messagebox.showerror(
                "Não foi possível salvar",
                "Os dados não foram gravados.\n\n"
                "Se o arquivo data/emprestimos.csv estiver aberto no Excel ou "
                "em outro programa, feche-o e tente de novo.\n\n"
                f"Detalhe: {exc}",
                parent=self.root)
            return False

    # ── CRUD ─────────────────────────────────────────────────────────────────

    def add_record(self):
        nome     = self.nome_var.get().strip()
        cpf      = self.cpf_var.get().strip()
        telefone = self.telefone_var.get().strip()
        livro    = self.livro_var.get().strip()
        data_emp = self.data_var.get().strip()

        if not all([nome, cpf, telefone, livro, data_emp]):
            messagebox.showerror("Erro", "Preencha todos os campos.")
            return
        if not validate_cpf(cpf):
            messagebox.showerror("Erro", "CPF inválido.")
            return
        try:
            data_emp = format_date(parse_date(data_emp))
        except ValueError:
            messagebox.showerror("Erro", "Data inválida. Use DD/MM/AAAA.")
            return

        # Verifica CPF duplicado com empréstimo em aberto
        digits = lambda s: "".join(c for c in s if c.isdigit())
        for r in self.records:
            if digits(r["cpf"]) == digits(cpf) and not r.get("devolvido"):
                if not messagebox.askyesno(
                    "CPF já cadastrado",
                    f"O CPF {cpf} já tem um empréstimo em aberto.\n"
                    f"Livro: {r['livro']}\n\nAdicionar mesmo assim?"):
                    return
                break

        self.records.append({"nome": nome, "cpf": cpf, "telefone": telefone,
                             "livro": livro, "data_emprestimo": data_emp,
                             "devolvido": False, "data_devolucao": ""})
        if not self._persistir():
            self.records.pop()
            self._load_tree()
            return
        self._load_tree()
        new_iid = str(len(self.records) - 1)
        self.tree.see(new_iid)
        self._flash_row(new_iid)
        self._flash_status(f"Empréstimo de {nome} adicionado.")
        self._clear_inputs()

    def delete_record(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um registro.")
            return
        if not messagebox.askyesno("Confirmar", "Deletar este registro permanentemente?"):
            return
        idx = int(sel[0])
        if 0 <= idx < len(self.records):
            removido = self.records.pop(idx)
            if not self._persistir():
                self.records.insert(idx, removido)
                self._load_tree()
                return
            self._load_tree()
            self._flash_status("Registro removido.")

    def reload_records(self):
        self.records = read_records()
        self._load_tree()
        self._flash_status("Dados recarregados do disco.")

    def mark_returned(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um registro.")
            return
        idx = int(sel[0])
        if not (0 <= idx < len(self.records)):
            return
        rec = self.records[idx]
        if rec.get("devolvido"):
            messagebox.showinfo("Info", "Este registro já está como devolvido.")
            return
        if not messagebox.askyesno("Confirmar", "Marcar como devolvido?"):
            return
        rec["devolvido"]     = True
        rec["data_devolucao"] = format_date(date.today())
        if not self._persistir():
            rec["devolvido"]     = False
            rec["data_devolucao"] = ""
            self._load_tree()
            return
        self._load_tree()
        self._flash_status(f"Devolução de {rec['nome']} registrada.")

    def renew_loan(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um registro.")
            return
        idx = int(sel[0])
        if not (0 <= idx < len(self.records)):
            return
        rec = self.records[idx]
        if rec.get("devolvido"):
            messagebox.showinfo("Info",
                                "Empréstimo já devolvido; não é possível renovar.")
            return
        try:
            ld = parse_date(rec["data_emprestimo"])
        except ValueError:
            messagebox.showerror("Erro", "Data de empréstimo inválida.")
            return
        anterior = rec["data_emprestimo"]
        rec["data_emprestimo"] = format_date(ld + timedelta(days=cfg.EXP_DAYS))
        if not self._persistir():
            rec["data_emprestimo"] = anterior
            self._load_tree()
            return
        self._load_tree()
        self._flash_status(f"Empréstimo de {rec['nome']} renovado.")

    # ── Busca e filtros ───────────────────────────────────────────────────────

    def _filtered_records(self):
        q  = self.search_var.get().strip().lower()
        sf = self._status_filter
        result = list(enumerate(self.records))

        if q:
            result = [(i, r) for i, r in result
                      if q in " ".join([r.get("nome",""), r.get("cpf",""),
                                        r.get("telefone",""), r.get("livro","")]).lower()]
        if sf == "aberto":
            result = [(i, r) for i, r in result
                      if not r.get("devolvido") and not self._is_expired_safe(r)]
        elif sf == "expirado":
            result = [(i, r) for i, r in result
                      if not r.get("devolvido") and self._is_expired_safe(r)]
        elif sf == "devolvido":
            result = [(i, r) for i, r in result if r.get("devolvido")]

        return result

    def _on_search(self, _event): self._load_tree()

    def clear_search(self):
        self.search_var.set("")
        self._load_tree()

    def _clear_inputs(self):
        for v in (self.nome_var, self.cpf_var, self.telefone_var, self.livro_var):
            v.set("")
        self.data_var.set(format_date(date.today()))

    # ── Configurações ─────────────────────────────────────────────────────────

    def _open_config(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Configurações")
        dlg.resizable(False, False)
        dlg.configure(bg=BG)
        dlg.grab_set()
        frm = tk.Frame(dlg, bg=BG, padx=24, pady=24)
        frm.pack()
        tk.Label(frm, text="Dias para expirar empréstimo:", bg=BG,
                 font=("Segoe UI", 10), fg=TEXT).grid(
            row=0, column=0, sticky="w", padx=(0, 12))
        exp_var = tk.StringVar(value=str(cfg.EXP_DAYS))
        FocusEntry(frm, textvariable=exp_var, width=6).grid(row=0, column=1)

        def _save():
            try:
                d = int(exp_var.get())
                if d < 1: raise ValueError
            except (ValueError, tk.TclError):
                messagebox.showerror("Erro", "Informe um número inteiro maior que zero.",
                                     parent=dlg)
                return
            cfg.save_settings(d)
            dlg.destroy()
            self._load_tree()
            self._flash_status(f"Prazo atualizado para {d} dias.")

        RoundedButton(frm, text="Salvar", command=_save,
                      bg=ACCENT, fg="white", hover_bg=ACCENT_H).grid(
            row=1, column=0, columnspan=2, pady=(16, 0), sticky="ew")
        dlg.wait_window()

    # ── Exportar ──────────────────────────────────────────────────────────────

    def _export(self):
        try:
            self._exportar()
        except OSError as exc:
            messagebox.showerror(
                "Não foi possível exportar",
                f"O relatório não foi salvo.\n\n"
                f"Se o arquivo estiver aberto em outro programa, feche-o.\n\n"
                f"Detalhe: {exc}",
                parent=self.root)

    def _exportar(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("CSV", "*.csv")],
            initialfile="emprestimos_relatorio", parent=self.root)
        if not path:
            return
        records = self._filtered_records()
        if path.lower().endswith(".csv"):
            import csv as _csv
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = _csv.writer(f)
                w.writerow(["Nome","CPF","Telefone","Livro",
                             "Data Empréstimo","Devolução","Dias","Status"])
                for _, rec in records:
                    st, dy = self._compute_status_days(rec)
                    w.writerow([rec.get("nome",""), rec.get("cpf",""),
                                 rec.get("telefone",""), rec.get("livro",""),
                                 rec.get("data_emprestimo",""),
                                 rec.get("data_devolucao","") or "-", dy, st])
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write("RELATÓRIO DE EMPRÉSTIMOS\n")
                f.write(f"Gerado em: {format_date(date.today())}\n")
                f.write("=" * 58 + "\n\n")
                for _, rec in records:
                    st, dy = self._compute_status_days(rec)
                    f.write(f"Nome:    {rec.get('nome','')}\n")
                    f.write(f"CPF:     {rec.get('cpf','')}\n")
                    f.write(f"Tel:     {rec.get('telefone','')}\n")
                    f.write(f"Livro:   {rec.get('livro','')}\n")
                    f.write(f"Emprest: {rec.get('data_emprestimo','')}\n")
                    f.write(f"Devol:   {rec.get('data_devolucao','') or '-'}\n")
                    f.write(f"Dias:    {dy}  |  Status: {st}\n")
                    f.write("-" * 40 + "\n")
        self._flash_status("Relatório exportado.")
        messagebox.showinfo("Exportado", f"Arquivo salvo:\n{path}")

    def _import(self):
        path = filedialog.askopenfilename(
            title="Importar empréstimos", filetypes=[("CSV", "*.csv")],
            parent=self.root)
        if not path:
            return
        import csv as _csv
        adicionados = 0
        ignorados = 0
        try:
            with open(path, "r", newline="", encoding="utf-8-sig") as f:
                reader = _csv.DictReader(f)
                for row in reader:
                    if not row:
                        continue
                    cpf = (row.get("cpf") or "").strip()
                    if not validate_cpf(cpf):
                        ignorados += 1
                        continue
                    try:
                        data_emp = format_date(
                            parse_date((row.get("data_emprestimo") or "").strip()))
                    except ValueError:
                        ignorados += 1
                        continue
                    rec = {
                        "nome": (row.get("nome") or "").strip(),
                        "cpf": cpf,
                        "telefone": (row.get("telefone") or "").strip(),
                        "livro": (row.get("livro") or "").strip(),
                        "data_emprestimo": data_emp,
                        "devolvido": (row.get("devolvido") or "").strip().lower()
                                     in {"1", "true", "sim", "yes"},
                        "data_devolucao": (row.get("data_devolucao") or "").strip(),
                    }
                    if not all([rec["nome"], rec["cpf"], rec["telefone"],
                                rec["livro"]]):
                        ignorados += 1
                        continue
                    if any(r["cpf"] == rec["cpf"] and
                           r["data_emprestimo"] == rec["data_emprestimo"] and
                           r["livro"] == rec["livro"] for r in self.records):
                        ignorados += 1
                        continue
                    self.records.append(rec)
                    adicionados += 1
            if adicionados:
                if not self._persistir():
                    del self.records[-adicionados:]
                    self._load_tree()
                    return
                self._load_tree()
            messagebox.showinfo(
                "Importação",
                f"{adicionados} empréstimo(s) importado(s).\n"
                f"{ignorados} linha(s) ignorada(s).",
                parent=self.root)
            if adicionados:
                self._flash_status(f"{adicionados} empréstimo(s) importado(s).")
        except OSError as exc:
            messagebox.showerror(
                "Não foi possível importar",
                f"O arquivo não foi lido.\n\nDetalhe: {exc}",
                parent=self.root)

    def _compute_status_days(self, rec):
        try:
            ld = parse_date(rec["data_emprestimo"])
            if rec.get("devolvido") and rec.get("data_devolucao"):
                return "Devolvido", calc_duration(ld, parse_date(rec["data_devolucao"]))
            return ("Expirado" if is_expired(ld) else "Em aberto"), calc_days(ld)
        except ValueError:
            return "Data inválida", "-"
