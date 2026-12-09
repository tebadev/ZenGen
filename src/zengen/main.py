import sys
import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

def on_activate(app): 
    window = Gtk.ApplicationWindow(application=app)
    window.set_default_size(800, 600)
    window.set_title('ZenGen')

    document_scroll = Gtk.ScrolledWindow()
    window.set_child(document_scroll)
    
    document_editor = Gtk.TextView()
    document_editor.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
    document_scroll.set_child(document_editor)

    window.present()

app = Gtk.Application(application_id="com.tebadev.zengen")
app.connect('activate', on_activate)

app.run(sys.argv)