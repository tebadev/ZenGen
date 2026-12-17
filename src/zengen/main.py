import sys
import gi

gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

from window import MainWindow


class ZenGenApp(Gtk.Application):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_accels_for_action('win.new', ['<Control>n'])
        self.set_accels_for_action('win.open', ['<Control>o'])
        self.set_accels_for_action('win.save', ['<Control>s'])
        self.set_accels_for_action('win.save_as', ['<Control><Shift>s'])
        self.connect('activate', self.on_activate)

    def on_activate(self, app):
        win = MainWindow(application=app)
        win.present()


app = ZenGenApp(application_id='io.github.esteban.zengen')
app.run(sys.argv)
