import ctypes
import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import time

def find_library():
    root = Path(__file__).parent.parent
    if sys.platform == "win32":
        names = ["mandelbrot.dll"]
        subdirs = ["Release", "Debug", ""]
        exts = [""]
    elif sys.platform == "darwin":
        names = ["libmandelbrot.dylib"]
        subdirs = [""]
        exts = [""]
    else:
        names = ["libmandelbrot.so"]
        subdirs = [""]
        exts = [""]

    for sub in subdirs:
        for name in names:
            p = root / "build" / "bin" / sub / name if sub else root / "build" / "bin" / name
            if p.exists():
                return p
    raise FileNotFoundError("Mandelbrot library not found.")

def load_compute_mandelbrot(lib):
    # Try undecorated name first
    try:
        func = lib.compute_mandelbrot
    except AttributeError:
        # On Windows, try decorated name
        try:
            func = getattr(lib, "_compute_mandelbrot@32")
        except AttributeError:
            raise RuntimeError("compute_mandelbrot not found in library")
    func.restype = None
    func.argtypes = [
        ctypes.POINTER(ctypes.c_uint32),
        ctypes.c_int, ctypes.c_int,
        ctypes.c_double, ctypes.c_double,
        ctypes.c_double, ctypes.c_double,
        ctypes.c_int,
    ]
    return func

def compute_mandelbrot_array(W=2000, H=2000, MAX_ITER=256,
                            x_min=-2.5, x_max=1.0, y_min=-1.1, y_max=1.1):
    lib_path = find_library()
    lib = ctypes.CDLL(str(lib_path))
    compute_mandelbrot = load_compute_mandelbrot(lib)
    buf = 100*np.ones(W * H, dtype=np.uint32)
    ptr = buf.ctypes.data_as(ctypes.POINTER(ctypes.c_uint32))
    compute_mandelbrot(
        ptr,
        W, H,
        x_min, x_max,
        y_min, y_max,
        MAX_ITER
    )
    return buf.reshape((H, W))


# Rendering
BUFFER = 1.2

def init_mandelbrot(x_min, x_max, y_min, y_max, W, H, MAX_ITER):
    fig, ax = plt.subplots(figsize=(10, 10))
    arr = compute_mandelbrot_array(x_min=x_min, x_max=x_max, y_min=y_min, y_max=y_max, W=W, H=H, MAX_ITER=MAX_ITER)
    im = ax.imshow(arr, cmap="inferno", origin="lower", extent=(x_min, x_max, y_min, y_max))
    fig.colorbar(im, ax=ax, label="Iterations")
    ax.set_title("Mandelbrot Set (CUDA)")
    #ax.axis("off")
    ax.set_aspect("equal", adjustable="box")
    fig.tight_layout()
    return fig, ax, im

def update_mandelbrot(im: 'AxesImage', x_min: float, x_max: float, y_min: float, y_max: float) -> None:
    
        width = (x_max - x_min)
        height = (y_max - y_min)
        xcenter = (x_min + x_max) / 2
        ycenter = (y_min + y_max) / 2
        
        x_rmin = xcenter - width*BUFFER/2
        x_rmax = xcenter + width*BUFFER/2
        y_rmin = ycenter - height*BUFFER/2
        y_rmax = ycenter + height*BUFFER/2
        
        t1 = time.time()
        arr = compute_mandelbrot_array(
            x_min=x_rmin,
            x_max=x_rmax,
            y_min=y_rmin,
            y_max=y_rmax,
            W=W, H=H, MAX_ITER=MAX_ITER)
        t2 = time.time()
        dt = (t2 - t1) * 1000
        print(f"Computed new Mandelbrot array for x=[{x_rmin:0.4e}, {x_rmax:0.4e}], y=[{y_rmin:0.4e}, {y_rmax:0.4e}] in {dt:.2f} msec")
        im.set_data(arr)
        im.set_extent((x_rmin, x_rmax, y_rmin, y_rmax))
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        fig.canvas.draw_idle()

if __name__ == "__main__":
    from matplotlib.image import AxesImage
    
    x_min, x_max = -2.5, 1.0
    y_min, y_max = -1.75, 1.75
    W, H, MAX_ITER = 1000, 1000, 512
    fig, ax, im = init_mandelbrot(x_min, x_max, y_min, y_max, W, H, MAX_ITER)

    
    

    from matplotlib.backend_bases import MouseEvent
    def on_scroll(event: MouseEvent) -> None:
        if event.inaxes != ax:
            return
        # Get current limits
        cur_xlim = ax.get_xlim()
        cur_ylim = ax.get_ylim()
        xdata = event.xdata
        ydata = event.ydata
        if xdata is None or ydata is None:
            return
        scale_factor = 0.8 if event.button == 'up' else 1/0.8
        # Calculate new limits
        new_width = (cur_xlim[1] - cur_xlim[0]) * scale_factor
        new_height = (cur_ylim[1] - cur_ylim[0]) * scale_factor
        relx = (xdata - cur_xlim[0]) / (cur_xlim[1] - cur_xlim[0])
        rely = (ydata - cur_ylim[0]) / (cur_ylim[1] - cur_ylim[0])
        new_x_min = xdata - relx * new_width
        new_x_max = xdata + (1 - relx) * new_width
        new_y_min = ydata - rely * new_height
        new_y_max = ydata + (1 - rely) * new_height
        update_mandelbrot(im, new_x_min, new_x_max, new_y_min, new_y_max)

    fig.canvas.mpl_connect('scroll_event', on_scroll)
    
    def on_draw(event:MouseEvent):
        ax = event.canvas.figure.axes[0]
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()
        
        x_min, x_max = xlim
        y_min, y_max = ylim
        
        
        update_mandelbrot(im, x_min, x_max, y_min, y_max)
        

    fig.canvas.mpl_connect('draw_event', on_draw)

    plt.show()