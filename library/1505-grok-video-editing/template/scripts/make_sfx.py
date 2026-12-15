"""Generate a small original SFX set (swish, tick, pop, drop) into assets/sfx/. No licensing worries."""
import numpy as np, pathlib
from scipy.io.wavfile import write
sr = 48000; rng = np.random.default_rng(7); d = pathlib.Path('assets/sfx'); d.mkdir(parents=True, exist_ok=True)
def save(n, x): write(d / f'{n}.wav', sr, np.rint(x / max(1e-9, abs(x).max()) * .5 * 32767).astype(np.int16))
t = lambda s: np.arange(int(s * sr)) / sr
a = t(.35); save('swish', rng.standard_normal(len(a)) * np.sin(np.pi * a / .35) ** 2)
a = t(.04); save('tick', np.sin(2 * np.pi * 2400 * a) * np.exp(-a / .008))
a = t(.09); save('pop', np.sin(2 * np.pi * (900 - 5000 * a) * a) * np.exp(-a / .025))
a = t(.6);  save('drop', np.sin(2 * np.pi * (50 + 120 * np.exp(-a / .05)) * a) * np.exp(-a / .2))
print('sfx ok')
