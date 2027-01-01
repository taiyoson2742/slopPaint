# Markup Paint

A small native Linux desktop app for drawing on image files. It is built with Python and GTK 4; it is not a browser app.

## Install and run

On Debian or Ubuntu:

```sh
sudo apt install python3 python3-gi gir1.2-gtk-4.0
git clone https://github.com/YOUR-NAME/markup-paint.git
cd markup-paint
chmod +x markup-paint.py
./markup-paint.py
```

Replace `YOUR-NAME/markup-paint` with the GitHub repository URL after publishing this folder. On other Linux distributions, install Python 3, PyGObject, GTK 4, and GdkPixbuf using the distribution package manager.

## Use

Choose **Open** to load an image, then drag on the canvas to draw red marks. Set brush size with the spin control. **Undo** removes the last stroke, **Clear marks** removes all strokes, and **Save As** exports a flattened PNG. You can also pass an image path when launching: `./markup-paint.py picture.png`.
