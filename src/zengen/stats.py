from gi.repository import Gtk


class StatsButton(Gtk.MenuButton):
    def __init__(self, buffer, css_provider):
        super().__init__()
        self.buffer = buffer

        popover = Gtk.Popover()
        popover_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        popover_box.set_margin_top(8)
        popover_box.set_margin_bottom(8)
        popover_box.set_margin_start(8)
        popover_box.set_margin_end(8)
        popover.set_child(popover_box)

        self.words_check = Gtk.CheckButton(label="Words")
        self.words_check.set_active(True)
        self.words_check.connect("toggled", self.on_option_toggled)
        popover_box.append(self.words_check)

        self.chars_check = Gtk.CheckButton(label="Characters")
        self.chars_check.set_active(True)
        self.chars_check.connect("toggled", self.on_option_toggled)
        popover_box.append(self.chars_check)

        self.set_label("0 words · 0 chars")
        self.set_direction(Gtk.ArrowType.UP)
        self.set_popover(popover)
        self.set_halign(Gtk.Align.END)
        self.set_valign(Gtk.Align.END)
        self.set_margin_start(12)
        self.set_margin_end(12)
        self.set_margin_top(12)
        self.set_margin_bottom(12)
        self.add_css_class("stats-button")
        self.get_style_context().add_provider(
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        self.buffer.connect("changed", self.on_buffer_changed)
        self.update()

    def on_option_toggled(self, _button):
        self.update()

    def on_buffer_changed(self, _buffer):
        self.update()

    def update(self):
        start = self.buffer.get_start_iter()
        end = self.buffer.get_end_iter()
        text = self.buffer.get_text(start, end, True)
        words = len(text.split())
        chars = len(text)

        parts = []
        if self.words_check.get_active():
            parts.append(f"{words} words")
        if self.chars_check.get_active():
            parts.append(f"{chars} chars")

        self.set_label(" · ".join(parts) if parts else "No stats")
