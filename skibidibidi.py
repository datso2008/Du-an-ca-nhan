"""
Một ngày của bạn đi đâu? - bản tkinter lấy cảm hứng từ
https://neal.fun/where-does-the-day-go/

24 giờ là một chiếc bình. Mỗi việc bạn làm đổ dần vào bình;
phần còn trống chính là thời gian rảnh còn lại.

Chạy:  python ngay_cua_ban.py      (chỉ cần tkinter, Python 3.8+)
"""
import os
import random
import tkinter as tk
import traceback
from tkinter import messagebox, ttk

# ----------------------------------------------------------------- cấu hình
BG, FG, MUTED = "#f7f4ee", "#222222", "#777777"
CANVAS_BG = "#1b1b22"
JAR_IN = "#262631"

# thứ tự đổ vào bình, từ đáy lên
STACK = ["sleep", "work", "morning", "commute", "lunch", "dinner",
         "phone", "other"]
COLORS = {
    "sleep": "#6b5bd6", "work": "#4c8bf5", "morning": "#f5c242",
    "commute": "#9aa0b4", "lunch": "#ef7b45", "dinner": "#e0562a",
    "phone": "#f2f2f2", "other": "#7d819c",
}
NAMES = {
    "sleep": "Ngủ", "work": "Làm việc/học", "morning": "Chuẩn bị buổi sáng",
    "commute": "Di chuyển (đi và về)", "lunch": "Bữa trưa",
    "dinner": "Bữa tối", "phone": "Dùng điện thoại",
    "other": "Xao nhãng khác (email, ăn vặt...)",
}

ACTIVITIES = [
    ("Xem Chúa tể những chiếc nhẫn: Hiệp hội nhẫn thần {n} lần", 204),
    ("Xem {n} trận bóng rổ NBA", 145),
    ("Bay từ Hà Nội đến Tokyo {n} lần", 300),
    ("Nghe trọn album Dark Side of the Moon {n} lần", 43),
    ("Đi bộ {n} vòng quanh Hồ Hoàn Kiếm", 30),
    ("Ngồi ăn {n} bát phở (thong thả)", 25),
]

TITLE_FONT = ("Helvetica", 22, "bold")
TEXT_FONT = ("Helvetica", 12)
BOLD_FONT = ("Helvetica", 12, "bold")

# kích thước canvas / bình
CW, CH = 820, 470
JX0, JX1, JY0, JY1 = 50, 290, 62, 446      # thân bình
JAR_H = JY1 - JY0


def fmt(minutes):
    minutes = int(round(minutes))
    h, m = divmod(minutes, 60)
    parts = []
    if h:
        parts.append(f"{h} giờ")
    if m or not h:
        parts.append(f"{m} phút")
    return " ".join(parts)


# -------------------------------------------------------------------- logic
def compute(s, step):
    """Số phút mỗi việc đổ vào bình ở bước `step`."""
    sleep = s["sleep"] * 60
    work = s["work"] * 60
    v = {k: 0.0 for k in STACK}
    v["sleep"] = sleep
    v["work"] = work
    if step >= 3:
        v["morning"] = s["morning"]
    if step >= 4:
        v["lunch"] = s["lunch"]
        v["work"] = max(0.0, work - s["lunch"])   # bữa trưa lấy từ giờ làm
        v["dinner"] = s["dinner"]
    if step >= 5:
        v["commute"] = 2 * s["commute"]
    if step >= 6:
        v["phone"] = float(s["phone"])
    if step >= 7:
        v["other"] = float(s["other"])
    return v


# ---------------------------------------------------------------------- UI
class App(tk.Tk):
    LAST = 8

    def __init__(self):
        super().__init__()
        self.title("Một ngày của bạn đi đâu? (v8)")
        self.configure(bg=BG)
        h = min(820, self.winfo_screenheight() - 90)
        self.geometry(f"860x{h}+40+10")
        self.minsize(840, 600)

        self.s = dict(work=8, sleep=8, morning=60, lunch=30, dinner=45,
                      commute=15, phone=120, other=60)
        self.step = 0
        self._keep = []
        self.act = random.choice(ACTIVITIES)
        self.disp = {k: 0.0 for k in STACK}      # giá trị đang hiển thị
        self.target = dict(self.disp)
        self._anim = None

        self.columnconfigure(0, weight=1)
        tk.Label(self, text="Một ngày của bạn đi đâu?", font=TITLE_FONT,
                 bg=BG, fg=FG, anchor="w").grid(
            row=0, column=0, sticky="ew", padx=24, pady=(14, 4))
        self.text = tk.Label(self, font=TEXT_FONT, bg=BG, fg=FG,
                             justify="left", anchor="nw", wraplength=810)
        self.text.grid(row=1, column=0, sticky="ew", padx=24)
        self.ctrl = tk.Frame(self, bg=BG)
        self.ctrl.grid(row=2, column=0, sticky="ew", padx=24, pady=(6, 0))

        self.viz = tk.Frame(self, bg=BG)
        self.canvas = tk.Canvas(self.viz, bg=CANVAS_BG, width=CW, height=CH,
                                highlightthickness=0)
        self.canvas.pack()
        self.viz.grid(row=3, column=0, pady=(8, 0))

        nav = tk.Frame(self, bg=BG)
        nav.grid(row=4, column=0, sticky="ew", padx=24, pady=10)
        self.btn_back = ttk.Button(nav, text="← Quay lại", command=self.back)
        self.btn_back.pack(side="left")
        self.btn_next = ttk.Button(nav, text="Tiếp tục →", command=self.next)
        self.btn_next.pack(side="right")
        self.lbl_step = tk.Label(nav, bg=BG, fg=MUTED, font=("Helvetica", 10))
        self.lbl_step.pack(side="top")

        self.show_step()

    # ------------------------------------------------------------ báo lỗi
    _err_shown = False

    def report_callback_exception(self, exc, val, tb):
        msg = "".join(traceback.format_exception(exc, val, tb))
        try:
            here = os.path.dirname(os.path.abspath(__file__))
            with open(os.path.join(here, "loi.log"), "a",
                      encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass
        if not self._err_shown:
            self._err_shown = True
            messagebox.showerror("Lỗi chương trình", msg[-1500:])

    # ------------------------------------------------------------ điều hướng
    def next(self):
        self.step = 0 if self.step == self.LAST else self.step + 1
        self.show_step()

    def back(self):
        if self.step > 0:
            self.step -= 1
            self.show_step()

    def show_step(self):
        for w in self.ctrl.winfo_children():
            w.destroy()
        self._keep.clear()
        st = self.step
        texts = {
            0: ("Bạn có bao giờ tự hỏi ngày của mình trôi đi đâu hết không?\n\n"
                "Một ngày có 24 giờ. Giấc ngủ chiếm khoảng 7 giờ, vậy vẫn còn "
                "17 giờ. Nhưng bạn có thấy mình có tới 17 giờ mỗi ngày không?\n\n"
                "Với 17 giờ đó, bạn có thể:"),
            1: ("Hãy tưởng tượng mỗi ngày là một chiếc bình chứa đúng 24 giờ. "
                "Mọi việc bạn làm đều được đổ dần vào bình, còn phần bình "
                "chưa đầy chính là thời gian rảnh của bạn.\n\n"
                "Trước hết, kéo các thanh trượt để cho biết mỗi ngày bạn ngủ "
                "và làm việc/đi học khoảng bao nhiêu giờ."),
            2: ("Nhìn xem, phần trống phía trên còn rất nhiều! Đó là lượng "
                "thời gian rảnh bạn nghĩ mình có.\n\nNhưng đó mới chỉ là hai "
                "khối lớn. Cuộc sống còn nhiều thứ nữa phải đổ vào bình..."),
            3: ("Việc đầu tiên: buổi sáng. Bạn mất bao lâu để thức dậy, vệ "
                "sinh, thay đồ và sẵn sàng ra khỏi nhà?"),
            4: ("Bạn còn phải ăn nữa. Bữa trưa nằm trong giờ làm của bạn, "
                "còn bữa tối thì lấy thẳng từ thời gian rảnh."),
            5: ("Có thể một ngày nào đó ta sẽ dịch chuyển tức thời. Còn bây "
                "giờ, bạn mất bao lâu để đến chỗ làm/học (một chiều)? "
                "Lượt về cũng phải tính."),
            6: ("Những khối lớn đã xong. Giờ đến những giọt nhỏ rơi vào bình "
                "suốt cả ngày: sự xao nhãng. Với hầu hết mọi người, thủ phạm "
                "lớn nhất là điện thoại.\n\nTính tổng cả ngày, bạn dùng "
                "điện thoại bao lâu?"),
            7: ("Điện thoại chỉ là một trong nhiều thứ ăn mòn ngày của bạn: "
                "ăn vặt, nói chuyện với người yêu, lướt YouTube, "
                "đi lại không có lý do...\n\nCộng tất cả những việc lặt vặt "
                "đó lại, mỗi ngày bạn mất khoảng bao lâu?"),
            8: "Và đây là chiếc bình ngày của bạn:",
        }
        self.text.config(text=texts[st])
        self.lbl_step.config(text=f"{st + 1} / {self.LAST + 1}")

        builders = {0: self.ui_intro, 1: self.ui_sliders, 3: self.ui_morning,
                    4: self.ui_meals, 5: self.ui_commute, 6: self.ui_phone,
                    7: self.ui_other, 8: self.ui_result}
        if st in builders:
            builders[st]()

        if st == 0:
            self.viz.grid_remove()
        else:
            self.viz.grid()
        self.btn_back.state(["disabled"] if st == 0 else ["!disabled"])
        self.btn_next.config(text="Làm lại ↺" if st == self.LAST else
                             ("Bắt đầu →" if st == 0 else "Tiếp tục →"))
        self.refresh_model()

    # ------------------------------------------------------------ các bước
    def ui_intro(self):
        self.act_lbl = tk.Label(self.ctrl, bg=BG, fg=FG,
                                font=("Helvetica", 14, "bold"))
        self.act_lbl.pack(side="left")
        ttk.Button(self.ctrl, text="Đổi gợi ý",
                   command=self.refresh_activity).pack(side="left", padx=12)
        self.refresh_activity(new=False)

    def refresh_activity(self, new=True):
        if new:
            self.act = random.choice([a for a in ACTIVITIES if a != self.act])
        tpl, dur = self.act
        self.act_lbl.config(text=tpl.format(n=1020 // dur))

    def ui_sliders(self):
        self.sl_lbls = {}
        rows = (("sleep", "Thời gian ngủ"),
                ("work", "Thời gian ở chỗ làm/trường"))
        for key, name in rows:
            lbl = tk.Label(self.ctrl, bg=BG, fg=FG, font=BOLD_FONT)
            lbl.pack(anchor="w", pady=(6, 0))
            sc = tk.Scale(self.ctrl, from_=0, to=12, resolution=0.5,
                          orient="horizontal", length=520, showvalue=False,
                          bg=BG, highlightthickness=0)
            sc.set(self.s[key])                       # đặt trước khi gắn command
            sc.config(command=lambda v, k=key: self.on_slide(k, v))
            sc.pack(anchor="w")
            self.sl_lbls[key] = (lbl, name)
        self.refresh_slider_labels()

    def refresh_slider_labels(self):
        for key, (lbl, name) in self.sl_lbls.items():
            lbl.config(text=f"{name} ({self.s[key]:g} giờ)")

    def on_slide(self, key, val):
        v = float(val)
        if abs(v - self.s[key]) < 1e-9:
            return
        self.s[key] = v
        self.refresh_slider_labels()
        self.refresh_model()

    def add_choice(self, key, title, options, prefix=""):
        tk.Label(self.ctrl, text=title, font=BOLD_FONT, bg=BG,
                 fg=FG).pack(anchor="w", pady=(8, 2))
        if len(options) > 6:
            names = [fmt(o) + (" (xin chia buồn)" if o == 180 else "")
                     for o in options]
            cb = ttk.Combobox(self.ctrl, state="readonly", values=names,
                              width=30)
            cb.current(options.index(self.s[key]))
            cb.pack(anchor="w")
            cb.bind("<<ComboboxSelected>>",
                    lambda e: self.set_val(key, options[cb.current()]))
            return
        var = tk.IntVar(value=self.s[key])
        self._keep.append(var)
        row = tk.Frame(self.ctrl, bg=BG)
        row.pack(anchor="w")
        for o in options:
            tk.Radiobutton(
                row, text=prefix + fmt(o), variable=var, value=o, bg=BG,
                fg=FG, activebackground=BG, font=TEXT_FONT,
                command=lambda: self.set_val(key, var.get())
            ).pack(side="left", padx=(0, 14))

    def set_val(self, key, value):
        self.s[key] = value
        self.refresh_model()

    def ui_morning(self):
        self.add_choice("morning", "Thời gian chuẩn bị buổi sáng",
                        [0, 30, 60, 90, 120])

    def ui_meals(self):
        self.add_choice("lunch", "Thời gian ăn trưa", [0, 30, 45, 60])
        self.add_choice("dinner", "Thời gian ăn tối", [0, 30, 45, 60])

    def ui_commute(self):
        self.add_choice("commute", "Thời gian đi đến chỗ làm/học (một chiều)",
                        list(range(0, 181, 15)))

    def ui_phone(self):
        self.add_choice("phone", "Thời gian dùng điện thoại mỗi ngày",
                        [0, 30, 60, 90, 120, 180, 240, 300, 360])

    def ui_other(self):
        self.add_choice("other", "Thời gian cho các việc xao nhãng khác mỗi ngày",
                        [0, 30, 60, 90, 120, 180])

    def ui_result(self):
        self.res = tk.Label(self.ctrl, bg=BG, fg=FG, font=("Helvetica", 13),
                            justify="left", wraplength=810)
        self.res.pack(anchor="w", pady=4)

    # --------------------------------------------------- mô hình + hoạt ảnh
    def refresh_model(self):
        if self.step == 0:
            return
        self.target = compute(self.s, self.step)
        if self._anim is None:
            self._anim = self.after(16, self._tick)
        self.draw()

    def _tick(self):
        self._anim = None
        moving = False
        for k in STACK:
            d = self.target[k] - self.disp[k]
            if abs(d) < 0.5:
                self.disp[k] = self.target[k]
            else:
                self.disp[k] += d * 0.18
                moving = True
        self.draw()
        if moving:
            self._anim = self.after(16, self._tick)

    # ------------------------------------------------------------ vẽ
    def draw(self):
        if self.step == 0:
            return
        c = self.canvas
        c.delete("all")

        total_t = sum(self.target.values())
        free_t = max(0.0, 1440 - total_t)
        over_t = max(0.0, total_t - 1440)
        total_d = sum(self.disp.values())
        scale = JAR_H / max(1440.0, total_d)        # px / phút

        # lòng bình
        c.create_rectangle(JX0, JY0, JX1, JY1, fill=JAR_IN, outline="")
        y = JY1
        for k in STACK:
            h = self.disp[k] * scale
            if h < 0.3:
                continue
            c.create_rectangle(JX0 + 4, y - h, JX1 - 4, y, fill=COLORS[k],
                               outline="")
            if h > 3:
                c.create_line(JX0 + 4, y - h, JX1 - 4, y - h, fill=JAR_IN)
            y -= h
        free_px = y - JY0
        if free_px > 30:
            c.create_text((JX0 + JX1) / 2, JY0 + free_px / 2, fill="#cfcfe0",
                          justify="center", font=("Helvetica", 12, "bold"),
                          text="Thời gian rảnh\n" + fmt(free_t))
        elif over_t > 0:
            c.create_text((JX0 + JX1) / 2, JY0 + 18, fill="#ff8a8a",
                          font=("Helvetica", 11, "bold"), text="BÌNH TRÀN!")

        # thành bình, nắp, vạch chia
        c.create_rectangle(JX0, JY0, JX1, JY1, outline="#e6e2d8", width=4)
        c.create_rectangle(JX0 - 8, JY0 - 20, JX1 + 8, JY0 - 4,
                           fill="#e6e2d8", outline="")
        c.create_text((JX0 + JX1) / 2, JY0 - 36, fill="#bbb",
                      font=("Helvetica", 10, "bold"), text="Bình 24 giờ")
        for hh in (6, 12, 18):
            yy = JY1 - JAR_H * hh / 24
            c.create_line(JX1 - 14, yy, JX1, yy, fill="#e6e2d8", width=2)
            c.create_text(JX1 + 8, yy, anchor="w", fill="#888",
                          font=("Helvetica", 8), text=f"{hh}h")

        # chú thích bên phải: từ trên xuống = ngược thứ tự đổ vào
        lx, ly = 360, JY0 - 4
        c.create_text(lx, ly, anchor="w", fill="#999",
                      font=("Helvetica", 10, "bold"),
                      text="Những gì đã đổ vào bình")
        ly += 28
        for k in reversed(STACK):
            if self.target[k] <= 0:
                continue
            c.create_rectangle(lx, ly - 7, lx + 14, ly + 7, fill=COLORS[k],
                               outline="")
            c.create_text(lx + 24, ly, anchor="w", fill="#e8e8ee",
                          font=("Helvetica", 11),
                          text=NAMES[k])
            c.create_text(CW - 24, ly, anchor="e", fill="#e8e8ee",
                          font=("Helvetica", 11, "bold"),
                          text=fmt(self.target[k]))
            ly += 28
        c.create_line(lx, ly - 8, CW - 24, ly - 8, fill="#444")
        ly += 10
        if over_t > 0:
            c.create_text(lx, ly, anchor="w", fill="#ff8a8a",
                          font=("Helvetica", 12, "bold"),
                          text="Ngày của bạn bị thiếu")
            c.create_text(CW - 24, ly, anchor="e", fill="#ff8a8a",
                          font=("Helvetica", 12, "bold"), text=fmt(over_t))
        else:
            c.create_text(lx, ly, anchor="w", fill="#7fe0a8",
                          font=("Helvetica", 12, "bold"),
                          text="Thời gian rảnh còn lại")
            c.create_text(CW - 24, ly, anchor="e", fill="#7fe0a8",
                          font=("Helvetica", 12, "bold"), text=fmt(free_t))

        if self.step == self.LAST:
            thought = max(0.0, 1440 - (self.s["sleep"] + self.s["work"]) * 60)
            if over_t > 0:
                real = ("Bình đã tràn: ngày của bạn không đủ thời gian cho "
                        f"mọi thứ, thiếu {fmt(over_t)}.")
            else:
                real = f"Thời gian rảnh thật sự còn lại:  {fmt(free_t)}"
            self.res.config(text=(
                f"Thời gian rảnh bạn tưởng mình có:  {fmt(thought)}\n"
                f"{real}\n\n"
                "\"Ngày của ta không phải những khối lớn mà là vô số giọt nhỏ; "
                "mỗi lần xao nhãng lại rỉ thêm một chút vào bình, cho tới "
                "khi ta tự hỏi ngày đã đi đâu.\""
                " ~ Đạt một lít ~"))


if __name__ == "__main__":
    App().mainloop()