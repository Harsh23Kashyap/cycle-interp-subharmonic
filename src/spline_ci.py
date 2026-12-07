"""Cycle spline model and cycle interpolation, reimplemented from Klassen (MCM 2022), sections 2 and 3.

Not derived from the author's code. Synthetic test signals only.
"""
import numpy as np
from scipy.interpolate import BSpline

SR = 44100
N_SAMPLES = 60184
F0 = 220.0
DEGREE = 3


def synth_signal(seed, n=N_SAMPLES, sr=SR, f0=F0, family="stationary"):
    """Decaying harmonics of f0 plus an f0/2 component, all in sine phase.

    Every component is zero at t = j / f0, so true cycle boundaries are known.
    Harmonic h decays at a rate that grows with h, so cycle shape evolves over time.
    family "drift": the f0/2 component decays at base_decay times a factor drawn log-uniform in [1/3, 3],
    so its amplitude relative to the cycle peak changes over the signal.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(n) / sr
    x = np.zeros(n)
    base_decay = rng.uniform(1.0, 3.0)
    for h in range(1, 9):
        amp = rng.uniform(0.2, 1.0) / h
        x += amp * np.exp(-base_decay * (1 + 0.3 * h) * t) * np.sin(2 * np.pi * h * f0 * t)
    sub_ratio = rng.uniform(0.1, 0.4)
    sub_factor = 1.0
    if family == "drift":
        sub_factor = float(np.exp(rng.uniform(np.log(1 / 3), np.log(3))))
    elif family != "stationary":
        raise ValueError(family)
    x += sub_ratio * np.exp(-base_decay * sub_factor * t) * np.sin(np.pi * f0 * t)
    x += rng.normal(0.0, 1e-3, n)
    return x / np.max(np.abs(x)), {"seed": seed, "family": family, "sub_ratio": sub_ratio,
                                   "base_decay": base_decay, "sub_decay_factor": sub_factor}


def zero_crossings(x):
    """Crossing times of the piecewise linear signal, in fractional samples."""
    s = np.signbit(x)
    idx = np.nonzero(s[:-1] != s[1:])[0]
    return idx + x[idx] / (x[idx] - x[idx + 1])


def cycle_ends(x, f0=F0, sr=SR):
    """Each cycle ends at the zero crossing closest to one period after the previous end."""
    zc = zero_crossings(x)
    period = sr / f0
    ends = [zc[0]]
    while True:
        target = ends[-1] + period
        if target > zc[-1]:
            break
        nxt = zc[np.argmin(np.abs(zc - target))]
        if nxt <= ends[-1]:
            break
        ends.append(nxt)
    return np.array(ends), len(zc)


def knots(k):
    return np.concatenate([[0.0] * 4, np.arange(1, k) / k, [1.0] * 4])


def interp_points(k):
    return np.concatenate([[0.5 / k], np.arange(1, k) / k, [1 - 0.5 / k]])


def collocation(k):
    """Matrix of the k+1 free basis functions (first and last coefficients fixed at 0) at the interpolation points."""
    m = BSpline.design_matrix(interp_points(k), knots(k), DEGREE).toarray()
    return m[:, 1:-1]


def fit_cycle(x, a, b, k, colloc):
    """Coefficients (length k+3) of the C2 cubic spline interpolating one cycle mapped to [0, 1]."""
    pts = a + interp_points(k) * (b - a)
    vals = np.interp(pts, np.arange(len(x)), x)
    c = np.zeros(k + 3)
    c[1:-1] = np.linalg.solve(colloc, vals)
    return c


def render(coefs, ends, n, k, scales=None):
    out = np.zeros(n)
    tk = knots(k)
    for j in range(len(ends) - 1):
        a, b = ends[j], ends[j + 1]
        idx = np.arange(int(np.ceil(a)), int(np.floor(b)) + 1)
        idx = idx[(idx >= 0) & (idx < n)]
        t = np.clip((idx - a) / (b - a), 0.0, 1.0)
        y = BSpline(tk, coefs[j], DEGREE)(t)
        if scales is not None:
            peak = np.max(np.abs(y))
            if peak > 0:
                y = y * scales[j] / peak
        out[idx] = y
    return out


def fit_all(x, ends, k):
    colloc = collocation(k)
    return np.array([fit_cycle(x, ends[j], ends[j + 1], k, colloc) for j in range(len(ends) - 1)])


def cycle_peaks(x, ends):
    peaks = []
    for j in range(len(ends) - 1):
        lo, hi = int(np.ceil(ends[j])), int(np.floor(ends[j + 1]))
        peaks.append(np.max(np.abs(x[lo:hi + 1])) if hi >= lo else 0.0)
    return np.array(peaks)


def key_schedule(name, n_cycles, m=5):
    last = n_cycles - 1
    if name == "regular":
        keys = list(range(0, last, m))
    elif name == "exponential":
        keys = [0] + [2 ** i for i in range(0, 32) if 2 ** i < last]
    elif name == "fibonacci":
        keys, a, b = [0, 1], 1, 2
        while b < last:
            keys.append(b)
            a, b = b, a + b
    else:
        raise ValueError(name)
    return sorted(set(keys + [last]))


def interpolate_cycles(coefs, keys):
    """Linear meta-splines: every coefficient index is interpolated linearly between key cycles."""
    out = np.empty_like(coefs)
    for a, b in zip(keys[:-1], keys[1:]):
        for j in range(a, b + 1):
            w = (j - a) / (b - a)
            out[j] = (1 - w) * coefs[a] + w * coefs[b]
    return out


def parabola_coefs(k):
    """B-spline coefficients of t(1-t) in the cycle basis (exact: it is a cubic spline vanishing at both ends)."""
    colloc = collocation(k)
    p = interp_points(k)
    c = np.zeros(k + 3)
    c[1:-1] = np.linalg.solve(colloc, p * (1 - p))
    return c


def alternating_amplitude(x, ends, per_cycle=False):
    """Least-squares amplitude of +/- t(1-t) per cycle, relative to cycle peak; the mean over cycles unless per_cycle."""
    rel = []
    for j in range(len(ends) - 1):
        a, b = ends[j], ends[j + 1]
        idx = np.arange(int(np.ceil(a)), int(np.floor(b)) + 1)
        t = (idx - a) / (b - a)
        p = t * (1 - t)
        amp = np.dot(x[idx], p) / np.dot(p, p)
        peak = np.max(np.abs(x[idx]))
        rel.append(((-1) ** j) * amp / peak if peak > 0 else 0.0)
    return np.array(rel) if per_cycle else float(np.mean(rel))


def key_alpha(rel, keys):
    """Extension: keep the relative amplitude only at key cycles and interpolate it linearly, like the coefficients."""
    return np.interp(np.arange(len(rel)), keys, rel[keys])


def add_subharmonic(coefs, peaks, alpha, k):
    pc = parabola_coefs(k)
    signs = (-1.0) ** np.arange(len(coefs))
    return coefs + (signs * alpha * peaks)[:, None] * pc[None, :]


def band_db(x, f, sr=SR, half_width=10.0):
    w = np.hanning(len(x))
    spec = np.abs(np.fft.rfft(x * w)) ** 2
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    sel = (freqs >= f - half_width) & (freqs <= f + half_width)
    return float(10 * np.log10(np.sum(spec[sel]) + 1e-300))


def run_conditions(seed, k=47, m=5, family="stationary", extension=False):
    """All model conditions for one synthetic signal. Returns band levels and deltas in dB.

    extension=True adds the key-interpolated amplitude condition for the Fibonacci schedule.
    """
    x, meta = synth_signal(seed, family=family)
    ends, n_zc = cycle_ends(x)
    coefs = fit_all(x, ends, k)
    peaks = cycle_peaks(x, ends)
    n_cyc = len(coefs)
    alpha = alternating_amplitude(x, ends)
    models = {"basic": render(coefs, ends, len(x), k)}
    for name in ("fibonacci", "exponential", "regular"):
        keys = key_schedule(name, n_cyc, m)
        ci = interpolate_cycles(coefs, keys)
        models[f"ci_{name}"] = render(ci, ends, len(x), k, scales=peaks)
        models[f"ci_{name}_parab"] = render(add_subharmonic(ci, peaks, alpha, k), ends, len(x), k, scales=peaks)
        meta[f"n_keys_{name}"] = len(keys)
        if extension and name == "fibonacci":
            alpha_j = key_alpha(alternating_amplitude(x, ends, per_cycle=True), keys)
            models["ci_fibonacci_keyalpha"] = render(add_subharmonic(ci, peaks, alpha_j, k), ends, len(x), k, scales=peaks)
    ref = {"sub": band_db(x, F0 / 2), "f0": band_db(x, F0)}
    row = {**meta, "n_cycles": n_cyc, "n_zero_crossings": int(n_zc), "alpha": alpha,
           "orig_sub_db": ref["sub"], "orig_f0_db": ref["f0"]}
    for name, y in models.items():
        row[f"{name}_dsub_db"] = band_db(y, F0 / 2) - ref["sub"]
        row[f"{name}_df0_db"] = band_db(y, F0) - ref["f0"]
    return row


def data_fraction(n_keys, coefs_per_key, n_cycles, n_samples):
    return (n_keys * coefs_per_key + n_cycles) / n_samples
