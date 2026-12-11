# -*- coding: utf-8 -*-
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from kivy.app import App
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(text):
        return get_display(arabic_reshaper.reshape(str(text)))
except Exception:
    def ar(text):
        return str(text)


KV = r"""
<MainUI>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: 0.055, 0.075, 0.12, 1
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: dp(54)
        Label:
            text: app.ar("عدّاد الوقت الضائع")
            font_size: "22sp"
            bold: True
            color: 0.95, 0.97, 1, 1
        Label:
            text: "TIME TRACKER"
            font_size: "11sp"
            color: 0.45, 0.75, 1, 1

    BoxLayout:
        size_hint_y: None
        height: dp(44)
        spacing: dp(5)
        Button:
            text: app.ar("تسجيل")
            on_release: app.show_record()
        Button:
            text: app.ar("اليوم")
            on_release: app.show_daily()
        Button:
            text: app.ar("الأسبوع")
            on_release: app.show_weekly()
        Button:
            text: app.ar("الفئات")
            on_release: app.show_categories()

    Label:
        id: status
        text: app.ar("سجّل كيف قضيت ساعات يومك")
        size_hint_y: None
        height: dp(32)
        color: 0.55, 0.85, 0.68, 1

    ScrollView:
        do_scroll_x: False
        GridLayout:
            id: content
            cols: 1
            spacing: dp(8)
            padding: dp(2)
            size_hint_y: None
            height: self.minimum_height
"""


class MainUI(BoxLayout):
    pass


class TimeTrackerApp(App):
    def build(self):
        self.title = "Time Tracker"
        self.db_path = Path(self.user_data_dir) / "time_tracker.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.db_path))
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS categories(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE
            );
            CREATE TABLE IF NOT EXISTS entries(
                day TEXT NOT NULL,
                hour INTEGER NOT NULL CHECK(hour BETWEEN 0 AND 23),
                category_id INTEGER NOT NULL,
                note TEXT DEFAULT '',
                PRIMARY KEY(day,hour),
                FOREIGN KEY(category_id) REFERENCES categories(id)
            );
        """)
        for name in ["Study", "Work", "Phone", "Sleep", "Sport", "Family", "Other"]:
            self.db.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (name,))
        self.db.commit()
        self.root_widget = Builder.load_string(KV)
        self.show_record()
        return self.root_widget

    def ar(self, text):
        return ar(text)

    def add_label(self, text, height=38, color=(0.9, 0.93, 1, 1), size=16):
        w = Label(text=ar(text), size_hint_y=None, height=dp(height),
                  color=color, font_size=f"{size}sp",
                  halign="right", valign="middle")
        w.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0]-dp(12), None)))
        self.root_widget.ids.content.add_widget(w)
        return w

    def add_widget(self, widget, height=46):
        widget.size_hint_y = None
        widget.height = dp(height)
        self.root_widget.ids.content.add_widget(widget)
        return widget

    def clear(self):
        self.root_widget.ids.content.clear_widgets()

    def set_status(self, text):
        self.root_widget.ids.status.text = ar(text)

    def get_categories(self):
        return self.db.execute("SELECT id,name FROM categories ORDER BY name").fetchall()

    def show_record(self):
        self.clear()
        now = datetime.now()
        self.add_label("تسجيل نشاط", 44, (0.4, 0.78, 1, 1), 20)
        self.add_label("التاريخ")
        self.day_input = self.add_widget(TextInput(
            text=date.today().isoformat(), multiline=False, hint_text="YYYY-MM-DD",
            size_hint_x=1, font_size="16sp"
        ), 48)
        self.add_label("الساعة (0 إلى 23) — الساعة الحالية تلقائياً")
        self.hour_input = self.add_widget(TextInput(
            text=str(now.hour), multiline=False, input_filter="int",
            hint_text="0 - 23", font_size="16sp"
        ), 48)
        self.add_label("الفئة")
        cats = self.get_categories()
        self.cat_map = {name: cid for cid, name in cats}
        self.cat_spinner = self.add_widget(__import__("kivy.uix.spinner", fromlist=["Spinner"]).Spinner(
            text=cats[0][1] if cats else "Other",
            values=[name for _, name in cats],
            size_hint_x=1
        ), 48)
        self.add_label("ملاحظة (اختياري)")
        self.note_input = self.add_widget(TextInput(
            multiline=False, hint_text="ماذا فعلت خلال هذه الساعة؟", font_size="16sp"
        ), 48)
        self.add_widget(Button(
            text=ar("حفظ النشاط / تعديل التسجيل"),
            background_normal="", background_color=(0.12, 0.48, 0.82, 1),
            on_release=lambda *_: self.save_entry()
        ), 52)
        self.add_widget(Button(
            text=ar("تحميل تسجيل الساعة المختارة"),
            on_release=lambda *_: self.load_entry()
        ), 46)
        self.add_label("ملاحظة: لكل ساعة تسجيل واحد فقط. حفظ ساعة موجودة يعدّلها.", 52,
                       (0.7, 0.75, 0.83, 1), 13)

    def valid_day_hour(self):
        try:
            day = date.fromisoformat(self.day_input.text.strip()).isoformat()
            hour = int(self.hour_input.text.strip())
            if not 0 <= hour <= 23:
                raise ValueError
            return day, hour
        except Exception:
            self.set_status("تحقق من التاريخ والساعة.")
            return None

    def save_entry(self):
        pair = self.valid_day_hour()
        if not pair:
            return
        day, hour = pair
        name = self.cat_spinner.text
        cid = self.cat_map.get(name)
        if cid is None:
            self.set_status("اختر فئة صحيحة.")
            return
        self.db.execute("""
            INSERT INTO entries(day,hour,category_id,note) VALUES(?,?,?,?)
            ON CONFLICT(day,hour) DO UPDATE SET
            category_id=excluded.category_id,note=excluded.note
        """, (day, hour, cid, self.note_input.text.strip()))
        self.db.commit()
        self.set_status(f"تم حفظ نشاط الساعة {hour}:00")

    def load_entry(self):
        pair = self.valid_day_hour()
        if not pair:
            return
        row = self.db.execute("""
            SELECT c.name,e.note FROM entries e JOIN categories c ON c.id=e.category_id
            WHERE e.day=? AND e.hour=?
        """, pair).fetchone()
        if not row:
            self.set_status("لا يوجد تسجيل لهذه الساعة.")
            return
        self.cat_spinner.text = row[0]
        self.note_input.text = row[1] or ""
        self.set_status("تم تحميل التسجيل. عدّله ثم اضغط حفظ.")

    def show_daily(self):
        self.clear()
        today = date.today().isoformat()
        self.add_label("ملخص اليوم", 44, (0.4, 0.78, 1, 1), 20)
        rows = self.db.execute("""
            SELECT c.name,COUNT(*) FROM entries e JOIN categories c ON c.id=e.category_id
            WHERE e.day=? GROUP BY c.id ORDER BY COUNT(*) DESC
        """, (today,)).fetchall()
        total = sum(n for _, n in rows)
        self.add_label(f"الساعات المسجلة: {total}/24")
        for name, count in rows:
            pct = count / 24 * 100
            bar = "█" * round(pct / 5) + "░" * (20 - round(pct / 5))
            self.add_label(f"{name}: {count} ساعة | {pct:.1f}%")
            self.add_label(bar, 24, (0.35, 0.8, 0.65, 1), 14)
        missing = 24 - total
        self.add_label(f"غير مسجل: {missing} ساعة | {missing/24*100:.1f}%")
        self.add_label("اضغط تسجيل لإضافة أو تعديل ساعة.", 40, (0.7,0.75,0.83,1), 13)

    def week_totals(self, start):
        end = start + timedelta(days=6)
        return dict(self.db.execute("""
            SELECT c.name,COUNT(*) FROM entries e JOIN categories c ON c.id=e.category_id
            WHERE e.day BETWEEN ? AND ? GROUP BY c.id
        """, (start.isoformat(), end.isoformat())).fetchall())

    def show_weekly(self):
        self.clear()
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        current = self.week_totals(monday)
        previous = self.week_totals(monday - timedelta(days=7))
        self.add_label("مقارنة الأسبوع", 44, (0.4, 0.78, 1, 1), 20)
        self.add_label(f"هذا الأسبوع يبدأ: {monday.isoformat()}")
        names = sorted(set(current) | set(previous))
        if not names:
            self.add_label("لا توجد تسجيلات بعد.")
        for name in names:
            a, b = current.get(name, 0), previous.get(name, 0)
            diff = a - b
            sign = "+" if diff > 0 else ""
            self.add_label(f"{name}: الحالي {a}س | السابق {b}س | التغيير {sign}{diff}س", 42)

    def show_categories(self):
        self.clear()
        self.add_label("إدارة الفئات", 44, (0.4, 0.78, 1, 1), 20)
        for cid, name in self.get_categories():
            self.add_label(f"• {name}", 34)
        self.add_widget(Button(text=ar("إضافة فئة"), on_release=lambda *_: self.category_popup()), 48)
        self.add_widget(Button(text=ar("حذف فئة"), on_release=lambda *_: self.delete_popup()), 48)
        self.add_label("لا يمكن حذف فئة مرتبطة بتسجيلات محفوظة.", 42,
                       (0.7,0.75,0.83,1), 13)

    def category_popup(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        field = TextInput(hint_text="اسم الفئة", multiline=False, size_hint_y=None, height=dp(46))
        box.add_widget(field)
        btn = Button(text=ar("إضافة"), size_hint_y=None, height=dp(46))
        box.add_widget(btn)
        popup = Popup(title=ar("فئة جديدة"), content=box, size_hint=(.85,.35))
        def add(*_):
            name = field.text.strip()
            if name:
                try:
                    self.db.execute("INSERT INTO categories(name) VALUES(?)", (name,))
                    self.db.commit()
                    self.set_status("تمت إضافة الفئة.")
                    popup.dismiss()
                    self.show_categories()
                except sqlite3.IntegrityError:
                    self.set_status("هذه الفئة موجودة بالفعل.")
        btn.bind(on_release=add)
        popup.open()

    def delete_popup(self):
        cats = self.get_categories()
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        popup = Popup(title=ar("اختر فئة للحذف"), content=box, size_hint=(.85,.8))
        for cid, name in cats:
            b = Button(text=name, size_hint_y=None, height=dp(42))
            def delete(_btn, category_id=cid, category_name=name):
                used = self.db.execute("SELECT COUNT(*) FROM entries WHERE category_id=?",
                                       (category_id,)).fetchone()[0]
                if used:
                    self.set_status("لا يمكن حذف فئة لها تسجيلات.")
                else:
                    self.db.execute("DELETE FROM categories WHERE id=?", (category_id,))
                    self.db.commit()
                    self.set_status(f"حُذفت الفئة: {category_name}")
                    popup.dismiss()
                    self.show_categories()
            b.bind(on_release=delete)
            box.add_widget(b)
        popup.open()

    def on_stop(self):
        if hasattr(self, "db"):
            self.db.close()


if __name__ == "__main__":
    TimeTrackerApp().run()
