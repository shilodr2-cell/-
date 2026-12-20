import subprocess, sys, threading
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.clock import Clock

class PackageManagerScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=8, spacing=8, **kwargs)
        self.add_widget(Label(text="ניהול ספריות (pip)", size_hint=(1, None),
                              height=36, bold=True, color=(0.2, 0.7, 1, 1)))
        row = GridLayout(cols=2, size_hint=(1, None), height=48, spacing=6)
        self.pkg_input = TextInput(hint_text="שם ספרייה, למשל: requests",
                                   multiline=False)
        row.add_widget(self.pkg_input)
        row.add_widget(Button(text="התקן +", on_press=self.install_pkg,
                              background_color=(0.1, 0.7, 0.3, 1)))
        self.add_widget(row)
        self.add_widget(Button(text="רענן רשימה", size_hint=(1, None), height=40,
                               on_press=lambda x: self.refresh()))
        self.list_container = GridLayout(cols=1, size_hint_y=None, spacing=4)
        scroll = ScrollView()
        scroll.add_widget(self.list_container)
        self.add_widget(scroll)
        self.status = Label(text="", size_hint=(1, None), height=28,
                            color=(1, 0.8, 0.2, 1))
        self.add_widget(self.status)
        self.refresh()

    def _python(self):
        return sys.executable or "python3"

    def refresh(self):
        self.status.text = "טוען רשימה..."
        threading.Thread(target=self._load_list, daemon=True).start()

    def _load_list(self):
        try:
            r = subprocess.run(
                [self._python(), "-m", "pip", "list", "--format=freeze",
                 "--disable-pip-version-check"],
                capture_output=True, text=True, timeout=120)
            lines = [l for l in r.stdout.strip().splitlines()
                     if "==" in l and not l.startswith("#")]
            Clock.schedule_once(lambda dt: self._render_list(lines))
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.status, "text", f"שגיאה: {e}"))

    def _render_list(self, lines):
        self.list_container.clear_widgets()
        self.list_container.height = max(len(lines) * 44, 100)
        for line in sorted(lines, key=lambda s: s.lower()):
            name, version = line.split("==", 1)
            row = GridLayout(cols=3, size_hint_y=None, height=40, spacing=4)
            row.add_widget(Label(text=name, font_size=14, bold=True))
            row.add_widget(Label(text=version, font_size=12,
                                 color=(0.6, 0.6, 0.6, 1)))
            row.add_widget(Button(text="הסר", size_hint_x=0.3,
                                  background_color=(0.8, 0.2, 0.2, 1),
                                  on_press=lambda inst, n=name: self._confirm_remove(n)))
            self.list_container.add_widget(row)
        if not lines:
            self.list_container.add_widget(Label(text="אין ספריות מותקנות"))
        self.status.text = f"{len(lines)} ספריות מותקנות"

    def install_pkg(self, instance):
        name = self.pkg_input.text.strip()
        if not name:
            return
        self.status.text = f"מתקין {name}..."
        threading.Thread(target=self._install, args=(name,), daemon=True).start()

    def _install(self, name):
        try:
            r = subprocess.run(
                [self._python(), "-m", "pip", "install", name,
                 "--disable-pip-version-check", "--no-input"],
                capture_output=True, text=True, timeout=600)
            msg = f"{name} הותקנה בהצלחה" if r.returncode == 0 \
                else f"התקנת {name} נכשלה: {r.stderr.strip()[-200:]}"
            Clock.schedule_once(lambda dt: setattr(self.status, "text", msg))
            self.refresh()
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.status, "text", f"שגיאה: {e}"))

    def _confirm_remove(self, name):
        box = BoxLayout(orientation="vertical", padding=10, spacing=10)
        box.add_widget(Label(text=f"להסיר את {name}?"))
        btns = GridLayout(cols=2, size_hint_y=None, height=44, spacing=6)
        popup = Popup(title="אישור הסרה", content=box, size_hint=(0.8, 0.3))

        def do_remove(inst):
            popup.dismiss()
            self.status.text = f"מסיר {name}..."
            threading.Thread(target=self._remove, args=(name,), daemon=True).start()

        btns.add_widget(Button(text="כן, הסר", background_color=(0.8, 0.2, 0.2, 1),
                               on_press=do_remove))
        btns.add_widget(Button(text="ביטול", on_press=lambda x: popup.dismiss()))
        box.add_widget(btns)
        popup.open()

    def _remove(self, name):
        try:
            r = subprocess.run(
                [self._python(), "-m", "pip", "uninstall", "-y", name],
                capture_output=True, text=True, timeout=300)
            msg = f"{name} הוסרה" if r.returncode == 0 else f"הסרת {name} נכשלה"
            Clock.schedule_once(lambda dt: setattr(self.status, "text", msg))
            self.refresh()
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.status, "text", f"שגיאה: {e}"))

    def _set_status(self, msg):
        self.status.text = msg
