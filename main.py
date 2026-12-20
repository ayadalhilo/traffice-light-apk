import os

from kivy.app import App
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, RoundedRectangle
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex, platform

OFF = {"red": "#4a1a1a", "yellow": "#4a4a1a", "green": "#1a4a1a"}
ON = {"red": "#ff2a2a", "yellow": "#ffd400", "green": "#22dd44"}
ORDER = ["red", "yellow", "green"]
KEYS = {"1": "red", "2": "yellow", "3": "green"}

HERE = os.path.dirname(os.path.abspath(__file__))

Window.clearcolor = get_color_from_hex("#111111")


class TrafficLight(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.active = None
        self.sound = SoundLoader.load(os.path.join(HERE, "beep.wav"))
        self.bind(pos=self.redraw, size=self.redraw)
        Window.bind(on_key_down=self.on_key_down)

    def beep(self):
        if self.sound:
            self.sound.stop()
            self.sound.play()

    def show(self, color):
        self.active = color
        self.beep()
        self.redraw()

    def geometry(self):
        d = min(self.width * 0.7, self.height / 3.6)
        gap = d * 0.1
        total = 3 * d + 2 * gap
        x = self.center_x - d / 2
        top = self.center_y + total / 2
        lamps = []
        for i, name in enumerate(ORDER):
            y = top - d - i * (d + gap)
            lamps.append((name, x, y, d))
        return lamps, total, d

    def redraw(self, *args):
        self.canvas.clear()
        lamps, total, d = self.geometry()
        pad = d * 0.15
        with self.canvas:
            Color(*get_color_from_hex("#222222"))
            RoundedRectangle(
                pos=(self.center_x - d / 2 - pad, self.center_y - total / 2 - pad),
                size=(d + 2 * pad, total + 2 * pad),
                radius=[d * 0.2],
            )
            for name, x, y, size in lamps:
                colors = ON if name == self.active else OFF
                Color(*get_color_from_hex(colors[name]))
                Ellipse(pos=(x, y), size=(size, size))

    def on_touch_down(self, touch):
        lamps, _, _ = self.geometry()
        for name, x, y, d in lamps:
            cx, cy = x + d / 2, y + d / 2
            if (touch.x - cx) ** 2 + (touch.y - cy) ** 2 <= (d / 2) ** 2:
                self.show(name)
                return True
        return super().on_touch_down(touch)

    def on_key_down(self, window, key, scancode, codepoint, modifiers):
        # Keyboard still works on desktop (for testing): 1, 2, 3, 0
        if codepoint in KEYS:
            self.show(KEYS[codepoint])
            return True
        if codepoint == "0" and platform != "android":
            App.get_running_app().stop()
            return True
        return False


class TrafficLightApp(App):
    title = "Traffic Light"

    def build(self):
        return TrafficLight()


if __name__ == "__main__":
    TrafficLightApp().run()
