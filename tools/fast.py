"""ctypes wrapper around libfastlife: fast evolution on a 512x512 dead-bordered grid."""
import ctypes, os, subprocess
_dir = os.path.dirname(os.path.abspath(__file__))
_so = os.path.join(_dir, "libfastlife.so")
if not os.path.exists(_so):      # built on first use; needs gcc
    subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", _so, os.path.join(_dir, "fastlife.c")], check=True)
_lib = ctypes.CDLL(_so)
_MAX = 8192
_in = (ctypes.c_int * (2 * _MAX))()
_out = (ctypes.c_int * (2 * _MAX))()
OFF = 2048

def evolve(cells, gens):
    """Return frozenset after `gens` generations, or None if the pattern reached the grid edge."""
    n = 0
    for x, y in cells:
        _in[2 * n] = x + OFF
        _in[2 * n + 1] = y + OFF
        n += 1
    r = _lib.evolve(_in, n, gens, _out, _MAX)
    if r < 0 or r > _MAX:
        return None
    return frozenset((_out[2 * i] - OFF, _out[2 * i + 1] - OFF) for i in range(r))
