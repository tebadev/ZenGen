import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

def on_activate(app): 
    window = Gtk.ApplicationWindow(application=app)

    window.set_default_size(800, 600)
    window.set_title('ZenGen')
    window.present()

app = Gtk.Application()
app.connect('activate', on_activate)

app.run(None)