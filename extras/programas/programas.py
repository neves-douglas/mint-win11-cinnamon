#!/usr/bin/env python3
"""Escolhe programas, instala e já deixa na barra."""
import sys
import threading
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Pango

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from catalog import APPS  # noqa: E402
from installer import run as install_run  # noqa: E402

CSS = b"""
window.picker-window {
  background-color: #202020;
  color: #ffffff;
}
.picker-chrome {
  background-color: #202020;
}
.picker-hero {
  padding: 22px 24px 10px 24px;
}
.picker-kicker {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.8px;
  color: rgba(255,255,255,0.45);
}
.picker-title {
  font-size: 22px;
  font-weight: 600;
  color: #ffffff;
  margin-top: 2px;
}
.picker-sub {
  font-size: 12.5px;
  color: rgba(255,255,255,0.58);
  margin-top: 6px;
}
.picker-toolbar {
  padding: 4px 24px 8px 24px;
}
.picker-toolbar button {
  background: transparent;
  border: none;
  box-shadow: none;
  color: #60cdff;
  font-size: 12px;
  padding: 2px 8px;
}
.picker-toolbar button:hover {
  color: #ffffff;
  background-color: rgba(255,255,255,0.06);
  border-radius: 4px;
}
.picker-scroll {
  background-color: #202020;
  border: none;
}
.picker-scroll > viewport {
  background-color: #202020;
}
.picker-list {
  background-color: #202020;
  padding: 0 16px 12px 16px;
}
.picker-cat {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.7px;
  color: rgba(255,255,255,0.42);
  padding: 14px 8px 6px 8px;
}
.picker-row {
  background-color: #2c2c2c;
  border-radius: 8px;
  padding: 10px 14px;
  margin: 3px 0;
  border: 1px solid rgba(255,255,255,0.04);
}
.picker-row:hover {
  background-color: #333333;
  border-color: rgba(255,255,255,0.08);
}
.picker-row:selected,
.picker-row:selected:hover {
  background-color: #2c2c2c;
}
.picker-name {
  font-size: 13.5px;
  font-weight: 600;
  color: #ffffff;
}
.picker-desc {
  font-size: 11.5px;
  color: rgba(255,255,255,0.48);
}
.picker-check {
  margin: 0 0 0 8px;
}
.picker-check check {
  min-width: 20px;
  min-height: 20px;
  border-radius: 4px;
  background-color: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.22);
  box-shadow: none;
}
.picker-check check:checked {
  background-color: #0078D4;
  border-color: #0078D4;
  color: #ffffff;
}
.picker-footer {
  background-color: #1b1b1b;
  border-top: 1px solid rgba(255,255,255,0.08);
  padding: 12px 20px;
}
.picker-count {
  font-size: 12.5px;
  color: rgba(255,255,255,0.55);
}
button.picker-ghost {
  background-color: rgba(255,255,255,0.06);
  color: #ffffff;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 4px;
  padding: 8px 16px;
  font-size: 13px;
  box-shadow: none;
}
button.picker-ghost:hover {
  background-color: rgba(255,255,255,0.10);
}
button.picker-primary {
  background-image: none;
  background-color: #0078D4;
  color: #ffffff;
  border: none;
  border-radius: 4px;
  padding: 8px 18px;
  font-size: 13px;
  font-weight: 600;
  box-shadow: none;
}
button.picker-primary:hover {
  background-color: #1a86d9;
}
button.picker-primary:disabled {
  background-color: #3d3d3d;
  color: rgba(255,255,255,0.35);
}
.picker-log {
  font-family: monospace;
  font-size: 11px;
  color: rgba(255,255,255,0.75);
  background-color: #161616;
  padding: 12px;
}
"""


def lookup_icon(theme, name, size=32):
    info = theme.lookup_icon(name, size, 0)
    if info:
        return name
    return "application-x-executable"


class AppPicker(Gtk.Window):
    def __init__(self):
        super().__init__(title="Programas")
        self.set_default_size(520, 720)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(False)
        self.connect("destroy", Gtk.main_quit)
        self.get_style_context().add_class("picker-window")
        self.busy = False

        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        self.theme = Gtk.IconTheme.get_default()
        self.checks = []

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        root.get_style_context().add_class("picker-chrome")
        self.add(root)

        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        hero.get_style_context().add_class("picker-hero")
        kicker = Gtk.Label(label="LINUX MINT  ·  WIN11", xalign=0)
        kicker.get_style_context().add_class("picker-kicker")
        title = Gtk.Label(label="Escolher programas", xalign=0)
        title.get_style_context().add_class("picker-title")
        sub = Gtk.Label(
            label="Selecione os programas que deseja instalar.\n"
            "Eles entram no sistema e já aparecem na barra.",
            xalign=0,
        )
        sub.get_style_context().add_class("picker-sub")
        sub.set_line_wrap(True)
        hero.pack_start(kicker, False, False, 0)
        hero.pack_start(title, False, False, 0)
        hero.pack_start(sub, False, False, 0)
        root.pack_start(hero, False, False, 0)

        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        toolbar.get_style_context().add_class("picker-toolbar")
        spacer = Gtk.Box()
        toolbar.pack_start(spacer, True, True, 0)
        self.btn_all = Gtk.Button(label="Marcar todos")
        self.btn_none = Gtk.Button(label="Limpar")
        self.btn_all.connect("clicked", lambda *_: self.set_all(True))
        self.btn_none.connect("clicked", lambda *_: self.set_all(False))
        toolbar.pack_start(self.btn_all, False, False, 0)
        toolbar.pack_start(self.btn_none, False, False, 0)
        root.pack_start(toolbar, False, False, 0)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.get_style_context().add_class("picker-scroll")
        scroll.set_shadow_type(Gtk.ShadowType.NONE)

        list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        list_box.get_style_context().add_class("picker-list")
        scroll.add(list_box)

        for category, items in APPS:
            cat = Gtk.Label(label=category.upper(), xalign=0)
            cat.get_style_context().add_class("picker-cat")
            list_box.pack_start(cat, False, False, 0)
            for app in items:
                list_box.pack_start(self._row(app), False, False, 0)

        log_scroll = Gtk.ScrolledWindow()
        log_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.set_cursor_visible(False)
        self.log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.log_view.get_style_context().add_class("picker-log")
        self.log_buf = self.log_view.get_buffer()
        log_scroll.add(self.log_view)

        self.stack.add_named(scroll, "list")
        self.stack.add_named(log_scroll, "log")
        root.pack_start(self.stack, True, True, 0)

        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        footer.get_style_context().add_class("picker-footer")
        self.count_label = Gtk.Label(xalign=0)
        self.count_label.get_style_context().add_class("picker-count")
        footer.pack_start(self.count_label, True, True, 0)

        self.btn_later = Gtk.Button(label="Agora não")
        self.btn_later.get_style_context().add_class("picker-ghost")
        self.btn_later.connect("clicked", lambda *_: self.destroy())
        footer.pack_start(self.btn_later, False, False, 0)

        self.btn_install = Gtk.Button(label="Instalar e fixar na barra")
        self.btn_install.get_style_context().add_class("picker-primary")
        self.btn_install.connect("clicked", self.on_install)
        footer.pack_start(self.btn_install, False, False, 0)
        root.pack_start(footer, False, False, 0)

        self.refresh_count()

    def _row(self, app):
        row = Gtk.EventBox()
        row.get_style_context().add_class("picker-row")

        inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        inner.set_valign(Gtk.Align.CENTER)

        image = Gtk.Image.new_from_icon_name(
            lookup_icon(self.theme, app["icon"]), Gtk.IconSize.DND
        )
        image.set_pixel_size(32)
        inner.pack_start(image, False, False, 0)

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        texts.set_valign(Gtk.Align.CENTER)
        n = Gtk.Label(label=app["name"], xalign=0)
        n.get_style_context().add_class("picker-name")
        n.set_ellipsize(Pango.EllipsizeMode.END)
        d = Gtk.Label(label=app["desc"], xalign=0)
        d.get_style_context().add_class("picker-desc")
        d.set_ellipsize(Pango.EllipsizeMode.END)
        texts.pack_start(n, False, False, 0)
        texts.pack_start(d, False, False, 0)
        inner.pack_start(texts, True, True, 0)

        check = Gtk.CheckButton()
        check.set_active(bool(app.get("default")))
        check.get_style_context().add_class("picker-check")
        check.connect("toggled", lambda *_: self.refresh_count())
        check.app_id = app["id"]
        check.app_name = app["name"]
        self.checks.append(check)
        inner.pack_start(check, False, False, 0)

        row.add(inner)
        row.connect("button-press-event", self._on_row_click, check)
        return row

    def _on_row_click(self, _widget, event, check):
        if self.busy or event.button != 1:
            return False
        alloc = check.get_allocation()
        if event.x < alloc.x:
            check.set_active(not check.get_active())
            return True
        return False

    def set_all(self, value):
        if self.busy:
            return
        for check in self.checks:
            check.set_active(value)

    def selected(self):
        return [c for c in self.checks if c.get_active()]

    def refresh_count(self):
        n = len(self.selected())
        if n == 0:
            self.count_label.set_text("Nenhum selecionado")
        elif n == 1:
            self.count_label.set_text("1 selecionado")
        else:
            self.count_label.set_text(f"{n} selecionados")
        self.btn_install.set_sensitive(n > 0 and not self.busy)

    def append_log(self, text):
        end = self.log_buf.get_end_iter()
        self.log_buf.insert(end, text + "\n")
        mark = self.log_buf.create_mark(None, self.log_buf.get_end_iter(), False)
        self.log_view.scroll_to_mark(mark, 0.0, False, 0, 0)
        return False

    def on_install(self, _btn):
        if self.busy:
            return
        ids = [c.app_id for c in self.selected()]
        if not ids:
            return
        self.busy = True
        self.btn_install.set_sensitive(False)
        self.btn_all.set_sensitive(False)
        self.btn_none.set_sensitive(False)
        self.btn_later.set_label("Fechar")
        self.count_label.set_text("Instalando…")
        self.stack.set_visible_child_name("log")
        self.append_log("Vai pedir a senha do Linux uma vez, se precisar.")
        self.append_log("Internet precisa estar ligada.\n")

        def work():
            err = None
            try:
                install_run(ids, lambda msg: GLib.idle_add(self.append_log, msg))
            except Exception as exc:
                err = str(exc)
                GLib.idle_add(self.append_log, "ERRO: " + err)

            def done():
                self.busy = False
                self.btn_install.set_sensitive(False)
                self.btn_install.set_label("Concluído")
                self.count_label.set_text("Pode fechar esta janela")
                dialog = Gtk.MessageDialog(
                    transient_for=self,
                    flags=0,
                    message_type=Gtk.MessageType.INFO if not err else Gtk.MessageType.WARNING,
                    buttons=Gtk.ButtonsType.OK,
                    text="Instalação concluída" if not err else "Terminou com aviso",
                )
                if err:
                    dialog.format_secondary_text(
                        "Alguns programas podem não ter instalado.\n"
                        "Olhe o log na janela.\n\n" + err
                    )
                else:
                    dialog.format_secondary_text(
                        "Os programas escolhidos foram instalados "
                        "e devem aparecer na barra.\n"
                        "Se um ícone não aparecer: Alt+F2, digite r, Enter."
                    )
                dialog.run()
                dialog.destroy()
                return False

            GLib.idle_add(done)

        threading.Thread(target=work, daemon=True).start()


def main():
    GLib.set_prgname("mint-win11-programas")
    win = AppPicker()
    win.show_all()
    if "--screenshot" in sys.argv:
        dest = Path(sys.argv[sys.argv.index("--screenshot") + 1])

        def capture():
            gdk_win = win.get_window()
            if gdk_win is None:
                return True
            w, h = win.get_size()
            pb = Gdk.pixbuf_get_from_window(gdk_win, 0, 0, w, h)
            if pb:
                dest.parent.mkdir(parents=True, exist_ok=True)
                pb.savev(str(dest), "png", [], [])
            Gtk.main_quit()
            return False

        GLib.timeout_add(700, capture)
    Gtk.main()


if __name__ == "__main__":
    main()
