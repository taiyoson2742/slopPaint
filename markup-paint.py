#!/usr/bin/env python3
"""A small native GTK 4 image markup tool."""
import sys, os
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Gdk','4.0')
from gi.repository import Gtk, Gdk, Gio, GLib, GdkPixbuf, cairo

class Paint(Gtk.Application):
    def __init__(self):
        super().__init__(application_id='org.simplefile.MarkupPaint', flags=Gio.ApplicationFlags.HANDLES_OPEN)
        self.connect('activate', self.activate); self.connect('open', self.open_files)
    def activate(self, app):
        if hasattr(self,'win'): self.win.present(); return
        self.win=Gtk.ApplicationWindow(application=self,title='Markup Paint',default_width=1000,default_height=700)
        box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL); self.win.set_child(box)
        bar=Gtk.Box(spacing=8); bar.set_margin_top(8); bar.set_margin_bottom(8); bar.set_margin_start(10); bar.set_margin_end(10); box.append(bar)
        for label,cb in [('Open',self.pick_open),('Save As',self.pick_save),('Undo',self.undo),('Clear marks',self.clear)]:
            b=Gtk.Button(label=label); b.connect('clicked',lambda _,f=cb:f()); bar.append(b)
        self.color=Gdk.RGBA(); self.color.parse('#e53935'); self.width=Gtk.SpinButton.new_with_range(1,80,1); self.width.set_value(5)
        bar.append(Gtk.Label(label='Brush')); bar.append(self.width)
        self.area=Gtk.DrawingArea(); self.area.set_hexpand(True); self.area.set_vexpand(True); self.area.set_content_width(900); self.area.set_content_height(600); self.area.set_draw_func(self.draw)
        box.append(self.area); self.base=None; self.strokes=[]; self.current=None; self.path=None
        for typ,fn in [(Gtk.GestureDrag,self.drag_begin)]:
            g=typ(); g.connect('drag-begin',fn); g.connect('drag-update',self.drag_update); g.connect('drag-end',self.drag_end); self.area.add_controller(g)
        self.win.present()
    def open_files(self, app, files, hint): self.activate(app); self.load(files[0].get_path())
    def pick_open(self):
        d=Gtk.FileChooserNative(title='Open image',transient_for=self.win,action=Gtk.FileChooserAction.OPEN,accept_label='Open'); d.connect('response',lambda d,r:self.load(d.get_file().get_path()) if r==Gtk.ResponseType.ACCEPT else None); d.show()
    def load(self,p):
        try: self.base=GdkPixbuf.Pixbuf.new_from_file(p); self.path=p; self.strokes=[]; self.area.set_content_width(self.base.get_width()); self.area.set_content_height(self.base.get_height()); self.area.queue_draw()
        except Exception as e: self.message(str(e))
    def pick_save(self):
        d=Gtk.FileChooserNative(title='Export marked image',transient_for=self.win,action=Gtk.FileChooserAction.SAVE,accept_label='Save'); d.set_current_name('marked.png'); d.connect('response',lambda d,r:self.save(d.get_file().get_path()) if r==Gtk.ResponseType.ACCEPT else None); d.show()
    def save(self,p):
        if self.base is None: return self.message('Open an image first.')
        surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,self.base.get_width(),self.base.get_height()); cr=cairo.Context(surf); Gdk.cairo_set_source_pixbuf(cr,self.base,0,0); cr.paint(); self.paint_strokes(cr); surf.write_to_png(p); self.path=p
    def draw(self,a,cr,w,h):
        if self.base: Gdk.cairo_set_source_pixbuf(cr,self.base,0,0); cr.paint()
        else: cr.set_source_rgb(.16,.18,.21); cr.paint(); cr.set_source_rgb(.8,.82,.85); cr.move_to(30,50); cr.show_text('Open an image to start marking it up')
        self.paint_strokes(cr)
    def paint_strokes(self,cr):
        for stroke in self.strokes:
            cr.set_source_rgba(*stroke['color']); cr.set_line_width(stroke['width']); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
            pts=stroke['pts'];
            if pts:
                cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.stroke()
    def drag_begin(self,g,x,y): self.current={'pts':[(x,y)],'color':(self.color.red,self.color.green,self.color.blue,1),'width':self.width.get_value()}; self.strokes.append(self.current); self.area.queue_draw()
    def drag_update(self,g,dx,dy):
        if self.current: x,y=g.get_start_point(); self.current['pts'].append((x+dx,y+dy)); self.area.queue_draw()
    def drag_end(self,*a): self.current=None
    def undo(self):
        if self.strokes: self.strokes.pop(); self.area.queue_draw()
    def clear(self): self.strokes=[]; self.area.queue_draw()
    def message(self,s):
        d=Gtk.AlertDialog(message=s); d.show(self.win)
Paint().run(sys.argv)
