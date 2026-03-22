# CUDA Mandelbrot Explorer

A vibe-coded hello world example of using GPU to compute things that are then hooked into python. This is the result of about 2.5 hours of work, of which a good hour or more was spent scrolling around the Mandelbrot image as well as cleaning up the rendering.

The code was initially generated with Claude (free from web browser) and then cleaned up with chat feature of Copilot. Almost no code was written by hand.

### Challenges that I faced:
- Making sure that I had the right drivers and extensions (CUDA, linters, compilers)
- Going from having almost zero idea how to compile CUDA code (and very little memory of how to compile C++ code, either!) to compiling it and linking it nicely with python
- Claude being really slow and honestly a little stupid. Using Copilot let the agent run code and change it directly, and I didn't want to spend $20 on a Claude subscription right away.

## Features
- CUDA-accelerated Mandelbrot computation (via mandelbrot.dll/so/dylib)
- Python interface using ctypes
- Interactive matplotlib explorer: zoom, scroll, and pan
- View constraints to keep the region within the mathematical extent
- Modular code for easy extension

## Requirements
- CUDA-capable GPU and drivers
- CMake
- Python 3.8+
- numpy
- matplotlib

## Build Instructions
   - Use CMake to configure and build the project:
     ```
     cmake -B build
     cmake --build build --config Release
     ```
   - The shared library will be in `build/bin/Release/` (Windows) or `build/bin/` (Linux/macOS). I did not test it on Linux, only Windows 11.

## Usage
Run via `.venv/bin/python python/main_run.py` to render a matplotlib figure. It is interactive with features:
- **Zoom:** Use the mouse scroll wheel to zoom in/out at the cursor location.
- **Pan:** Use the pan tool in the matplotlib toolbar.
- **Region constraints:** The view is automatically kept within the allowed Mandelbrot extent.

The frame rate seems pretty low (maybe 10Hz) and I suspect that mostly comes from updating the figure data. A ToDo would be to pipe GPU data directly to screen, which would likely make it much much faster.

## Project Structure
- `src/` — CUDA and C++ source code
- `include/` — C++/CUDA headers
- `python/` — Python scripts for visualization and testing
- `build/` — Build artifacts (ignored by git)
- `.gitignore` — Excludes build, cache, and temp files
- `pyproject.toml` — Python packaging metadata
