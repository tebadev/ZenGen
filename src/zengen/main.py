import sys
import gi

gi.require_version('Gtk', '4.0')
from gi.repository import Gtk


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.set_default_size(800, 600)
        self.set_title('ZenGen')

        document_scroll = Gtk.ScrolledWindow()
        self.set_child(document_scroll)

        self.document_editor = Gtk.TextView()
        self.buffer = self.document_editor.get_buffer()
        self.document_editor.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        document_scroll.set_child(self.document_editor)


class ZenGenApp(Gtk.Application):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.connect('activate', self.on_activate)

    def on_activate(self, app):
        win = MainWindow(application=app)
        win.present()


app = ZenGenApp(application_id='io.github.esteban.zengen')
app.run(sys.argv)