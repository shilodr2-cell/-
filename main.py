import os, threading
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.utils import platform
from runner import ScriptRunner
from packages import PackageManagerScreen
from kivy.clock import Clock

class PyRunnerApp(App):
    def build(self):
        self.title = "PyRunner"
        self.runner = ScriptRunner(on_output=self.append_output)
        self.root_layout = BoxLayout(orientation="vertical")

        nav = GridLayout(cols=2, size_hint=(1, None), height=44, spacing=4)
        nav.add_widget(Button(text="הרצה", on_press=self.show_run))
        nav.add_widget(Button(text="ספריות", on_press=self.show_packages))
        self.root_layout.add_widget(nav)

        self.run_screen = self._build_run_screen()
        self.pkg_screen = PackageManagerScreen()
        self.root_layout.add_widget(self.run_screen)
        self.current = self.run_screen
        return self.root_layout

    def _build_run_screen(self):
        screen = BoxLayout(orientation="vertical", padding=8, spacing=8)
        actions = GridLayout(cols=3, size_hint=(1, None), height=48, spacing=6)
        actions.add_widget(Button(text="פתח קובץ", on_press=self.open_file))
        actions.add_widget(Button(text="הרץ", on_press=self.run_script,
                                  background_color=(0.1, 0.7, 0.3, 1)))
        actions.add_widget(Button(text="עצור", on_press=self.stop_script,
                                  background_color=(0.8, 0.2, 0.2, 1)))
        screen.add_widget(actions)
        self.code_input = TextInput(text="# כתוב קוד פייתון כאן\n",
                                    font_size=13, size_hint=(1, 0.55))
        screen.add_widget(self.code_input)
        screen.add_widget(Label(text="מסוף:", size_hint=(1, None), height=24))
        self.console = TextInput(readonly=True,
                                 background_color=(0.08, 0.08, 0.1, 1),
                                 foreground_color=(0.9, 0.9, 0.9, 1),
                                 font_size=12, size_hint=(1, 0.35))
        screen.add_widget(self.console)
        return screen

    def show_run(self, instance):
        self._switch(self.run_screen)

    def show_packages(self, instance):
        self._switch(self.pkg_screen)

    def _switch(self, target):
        self.root_layout.remove_widget(self.current)
        self.root_layout.add_widget(target)
        self.current = target

    def open_file(self, instance):
        if platform == "android":
            path = "/sdcard/"
        else:
            path = os.getcwd()
        pys = [f for f in os.listdir(path) if f.endswith(".py")] \
            if os.path.isdir(path) else []
        if pys:
            with open(os.path.join(path, pys[0]), encoding="utf-8") as f:
                self.code_input.text = f.read()
            self.append_output(f"[נטען] {pys[0]}\n")
        else:
            self.append_output(f"[שגיאה] לא נמצאו קבצי py ב-{path}\n")

    def run_script(self, instance):
        code = self.code_input.text
        self.append_output("\n--- מתחיל הרצה ---\n")
        threading.Thread(target=self.runner.run, args=(code,), daemon=True).start()

    def stop_script(self, instance):
        self.runner.stop()
        self.append_output("\n[הופסק]\n")

    def append_output(self, text):
        Clock.schedule_once(lambda dt: setattr(self.console, "text",
                                               self.console.text

_The connection dropped before the answer finished. Ask me to continue and I will carry on._
