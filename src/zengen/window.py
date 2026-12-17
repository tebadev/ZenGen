from gi.repository import Gtk, Gio, GLib
from pathlib import Path

from file_service import load_text, save_text


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_path = None
        self.is_modified = False
        self._force_close = False
        self._pending_action = None
        self._after_save_action = None

        self.set_default_size(1000, 650)
        self.set_size_request(800, 600)
        self.set_title('ZenGen')

        self._build_headerbar()
        self._setup_actions()

        overlay = Gtk.Overlay()
        self.set_child(overlay)

        self._build_editor(overlay)
        css_provider = self._load_css_provider()
        self._build_stats(overlay, css_provider)

        self.maximize()
        self.update_window_title()
        self.update_counter()
        self.connect("close-request", self.on_close_request)

    def _build_headerbar(self):
        header = Gtk.HeaderBar()
        self.set_titlebar(header)

        menu = Gio.Menu.new()
        menu.append('New', 'win.new')
        menu.append('Open', 'win.open')
        menu.append('Save', 'win.save')
        menu.append('Save As', 'win.save_as')

        popover = Gtk.PopoverMenu()
        popover.set_menu_model(menu)
        popover.set_size_request(220, -1)

        menu_button = Gtk.MenuButton()
        menu_button.set_icon_name('open-menu-symbolic')
        menu_button.set_tooltip_text('Main menu')
        menu_button.set_popover(popover)
        header.pack_start(menu_button)

    def _setup_actions(self):
        new_action = Gio.SimpleAction.new('new', None)
        new_action.connect('activate', self.on_new_action)
        self.add_action(new_action)

        open_action = Gio.SimpleAction.new('open', None)
        open_action.connect('activate', self.on_open_action)
        self.add_action(open_action)

        save_action = Gio.SimpleAction.new('save', None)
        save_action.connect('activate', self.on_save_action)
        self.add_action(save_action)

        save_as_action = Gio.SimpleAction.new('save_as', None)
        save_as_action.connect('activate', self.on_save_as_action)
        self.add_action(save_as_action)

    def _build_editor(self, overlay):
        self.document_scroll = Gtk.ScrolledWindow()
        overlay.set_child(self.document_scroll)

        editor_container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.document_scroll.set_child(editor_container)

        self.document_editor = Gtk.TextView()
        self.document_editor.update_property(
            [Gtk.AccessibleProperty.LABEL],
            ["Document"]
        )
        self.buffer = self.document_editor.get_buffer()
        self.buffer.connect('changed', self.on_buffer_changed)
        self.document_editor.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)

        self.document_editor.set_size_request(800, -1)
        self.document_editor.set_halign(Gtk.Align.CENTER)
        self.document_editor.set_vexpand(True)

        editor_container.append(self.document_editor)

        self.document_editor.set_left_margin(16)
        self.document_editor.set_right_margin(16)
        self.document_editor.set_top_margin(16)
        self.document_editor.set_bottom_margin(56)

        self.document_editor.set_pixels_above_lines(4)
        self.document_editor.set_pixels_below_lines(4)
        self.document_editor.set_pixels_inside_wrap(6)

    def _load_css_provider(self):
        css_provider = Gtk.CssProvider()
        css_path = Path(__file__).resolve().parents[2] / "data" / "style.css"
        css_provider.load_from_path(str(css_path))

        self.get_style_context().add_provider(
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        self.document_scroll.get_style_context().add_provider(
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        self.document_editor.get_style_context().add_provider(
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        return css_provider

    def _build_stats(self, overlay, css_provider):
        popover = Gtk.Popover()
        popover_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        popover_box.set_margin_top(8)
        popover_box.set_margin_bottom(8)
        popover_box.set_margin_start(8)
        popover_box.set_margin_end(8)
        popover.set_child(popover_box)

        self.words_check = Gtk.CheckButton(label="Words")
        self.words_check.set_active(True)
        self.words_check.connect("toggled", self.on_counter_option_toggled)
        popover_box.append(self.words_check)

        self.chars_check = Gtk.CheckButton(label="Characters")
        self.chars_check.set_active(True)
        self.chars_check.connect("toggled", self.on_counter_option_toggled)
        popover_box.append(self.chars_check)

        self.counter_button = Gtk.MenuButton()
        self.counter_button.set_label("0 words · 0 chars")
        self.counter_button.set_direction(Gtk.ArrowType.UP)
        self.counter_button.set_popover(popover)
        self.counter_button.set_halign(Gtk.Align.END)
        self.counter_button.set_valign(Gtk.Align.END)
        self.counter_button.set_margin_start(12)
        self.counter_button.set_margin_end(12)
        self.counter_button.set_margin_top(12)
        self.counter_button.set_margin_bottom(12)
        self.counter_button.add_css_class("stats-button")
        self.counter_button.get_style_context().add_provider(
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        overlay.add_overlay(self.counter_button)

    def on_counter_option_toggled(self, _button):
        self.update_counter()

    def update_counter(self):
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

        self.counter_button.set_label(" · ".join(parts) if parts else "No stats")

    def on_buffer_changed(self, buffer):
        if not self.is_modified:
            self.is_modified = True
            self.update_window_title()
        self.update_counter()

    def update_window_title(self):
        if self.current_path is None:
            name = 'ZenGen'
        else:
            name = f'{Path(self.current_path).name} - ZenGen'

        if self.is_modified:
            self.set_title(f'*{name}')
        else:
            self.set_title(name)

    def on_new_action(self, action, param):
        if self.is_modified:
            self.confirm_unsaved_changes(self.new_document)
        else:
            self.new_document()

    def new_document(self):
        self.buffer.set_text("", -1)
        self.current_path = None
        self.is_modified = False
        self.update_window_title()

    def show_open_dialog(self):
        dialog = Gtk.FileChooserNative.new(
            "Open File",
            self,
            Gtk.FileChooserAction.OPEN,
            "_Open",
            "_Cancel",
        )

        filtro = Gtk.FileFilter()
        filtro.set_name("Text files")
        filtro.add_mime_type("text/plain")
        filtro.add_mime_type("text/markdown")
        dialog.add_filter(filtro)

        dialog.connect("response", self.on_open_response)
        dialog.show()

    def on_open_action(self, action, param):
        if self.is_modified:
            self.confirm_unsaved_changes(self.show_open_dialog)
        else:
            self.show_open_dialog()

    def confirm_unsaved_changes(self, on_confirmed_action):
        self._pending_action = on_confirmed_action

        dialog = Gtk.AlertDialog()
        dialog.set_message("Unsaved changes")
        dialog.set_detail("You have unsaved changes. Save before continuing?")
        dialog.set_buttons(["Cancel", "Discard", "Save"])
        dialog.set_cancel_button(0)
        dialog.set_default_button(2)
        dialog.choose(self, None, self.on_confirm_unsaved_response)

    def on_confirm_unsaved_response(self, dialog, result):
        try:
            response = dialog.choose_finish(result)
        except Exception:
            response = 0

        action = getattr(self, "_pending_action", None)
        self._pending_action = None

        if response == 1 and action is not None:
            action()
        elif response == 2:
            self.save_document(on_saved=action)

    def on_close_request(self, window):
        if not self.is_modified or self._force_close:
            return False

        self.confirm_unsaved_changes(self._confirm_close)
        return True

    def _confirm_close(self):
        self._force_close = True
        self.close()

    def on_open_response(self, dialog, response):
        if response == Gtk.ResponseType.ACCEPT:
            file = dialog.get_file()

            if file is not None:
                path = file.get_path()
                if path is None:
                    uri = file.get_uri()
                    path, _ = GLib.filename_from_uri(uri)

                content = load_text(path)
                self.buffer.set_text(content, -1)
                self.current_path = path
                self.is_modified = False
                self.update_window_title()

        dialog.destroy()

    def on_save_action(self, action, param):
        self.save_document()

    def save_document(self, on_saved=None):
        if self.current_path is not None:
            self.save_to_path(self.current_path)
            if on_saved is not None:
                on_saved()
            return

        self.show_save_dialog(on_saved=on_saved)

    def save_to_path(self, path):
        start = self.buffer.get_start_iter()
        end = self.buffer.get_end_iter()
        text = self.buffer.get_text(start, end, True)

        save_text(path, text)
        self.current_path = path
        self.is_modified = False
        self.update_window_title()

    def show_save_dialog(self, on_saved=None):
        self._after_save_action = on_saved
        dialog = Gtk.FileChooserNative.new(
            "Save File",
            self,
            Gtk.FileChooserAction.SAVE,
            "_Save",
            "_Cancel",
        )
        dialog.set_current_name("untitled.txt")

        filtro = Gtk.FileFilter()
        filtro.set_name("Text files")
        filtro.add_mime_type("text/plain")
        filtro.add_mime_type("text/markdown")
        dialog.add_filter(filtro)

        dialog.connect("response", self.on_save_response)
        dialog.show()

    def on_save_response(self, dialog, response):
        saved = False
        if response == Gtk.ResponseType.ACCEPT:
            file = dialog.get_file()
            if file is not None:
                path = file.get_path()
                if path is None:
                    uri = file.get_uri()
                    path, _ = GLib.filename_from_uri(uri)

                self.save_to_path(path)
                saved = True

        dialog.destroy()

        action = getattr(self, "_after_save_action", None)
        self._after_save_action = None
        if saved and action is not None:
            action()

    def on_save_as_action(self, action, param):
        self.show_save_dialog()