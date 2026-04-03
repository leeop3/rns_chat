from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
from backend import RNSBackend

class ChatScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.layout = BoxLayout(orientation='vertical', padding=10)
        self.log = Label(text="RNS Ready. Waiting for messages...", halign="left", valign="top")
        self.log.bind(size=self.log.setter('text_size'))
        self.input = TextInput(size_hint_y=None, height=100, multiline=False)
        self.btn = Button(text="Send", size_hint_y=None, height=100)
        self.btn.bind(on_release=self.send)
        self.layout.add_widget(self.log)
        self.layout.add_widget(self.input)
        self.layout.add_widget(self.btn)
        self.add_widget(self.layout)
    def send(self, *args):
        App.get_running_app().backend.send_text("deadbeef", self.input.text)
        self.log.text += f"\nMe: {self.input.text}"
        self.input.text = ""

class RNSApp(App):
    def build(self):
        self.backend = RNSBackend(self.user_data_dir, self)
        self.backend.start_rns("User")
        sm = ScreenManager()
        sm.add_widget(ChatScreen(name='chat'))
        return sm
    def on_message_received(self, sender, data, is_img):
        Clock.schedule_once(lambda dt: self._update_ui(sender, data))
    def _update_ui(self, sender, data):
        self.root.get_screen('chat').log.text += f"\n{sender}: {data}"

if __name__ == "__main__": RNSApp().run()
