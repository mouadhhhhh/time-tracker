import runpy
import traceback

try:
    runpy.run_module("app_main", run_name="__main__", alter_sys=True)
except Exception:
    error = traceback.format_exc()
    print(error)

    from kivy.app import App
    from kivy.uix.textinput import TextInput

    class CrashApp(App):
        def build(self):
            return TextInput(text=error, readonly=True)

    CrashApp().run()
