import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import spline_ci as s  # noqa: E402

TEST_SEED = 777777


def test_spline_interpolates_at_points():
    k = 47
    x = np.sin(np.linspace(0, 2 * np.pi, 201))
    c = s.fit_cycle(x, 0.0, 200.0, k, s.collocation(k))
    from scipy.interpolate import BSpline
    y = BSpline(s.knots(k), c, 3)(s.interp_points(k))
    want = np.interp(s.interp_points(k) * 200.0, np.arange(201), x)
    assert np.allclose(y, want, atol=1e-10)
    assert c[0] == 0 and c[-1] == 0


def test_parabola_is_exact():
    from scipy.interpolate import BSpline
    k = 47
    t = np.linspace(0, 1, 500)
    y = BSpline(s.knots(k), s.parabola_coefs(k), 3)(t)
    assert np.allclose(y, t * (1 - t), atol=1e-12)


def test_key_schedules():
    assert s.key_schedule("fibonacci", 302) == [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 301]
    assert s.key_schedule("exponential", 302)[:5] == [0, 1, 2, 4, 8]
    assert s.key_schedule("regular", 21, m=5) == [0, 5, 10, 15, 20]


def test_interpolation_keeps_keys():
    coefs = np.random.default_rng(0).normal(size=(30, 50))
    keys = s.key_schedule("fibonacci", 30)
    out = s.interpolate_cycles(coefs, keys)
    assert np.allclose(out[keys], coefs[keys])
    assert np.allclose(out[4], 0.5 * (coefs[3] + coefs[5]))


def test_cycle_ends_near_true_boundaries():
    x, _ = s.synth_signal(TEST_SEED)
    ends, _ = s.cycle_ends(x)
    period = s.SR / s.F0
    r = ends[2:] / period
    assert np.max(np.abs(r - np.round(r))) * period < 2.0


def test_basic_model_keeps_bands():
    row = s.run_conditions(TEST_SEED)
    assert abs(row["basic_dsub_db"]) < 0.5 and abs(row["basic_df0_db"]) < 0.5


def test_drift_family_and_extension_condition():
    row = s.run_conditions(TEST_SEED, family="drift", extension=True)
    assert "ci_fibonacci_keyalpha_dsub_db" in row
    assert 1 / 3 <= row["sub_decay_factor"] <= 3


def test_data_fraction_arithmetic():
    assert s.data_fraction(12, 64, 302, 60184) == pytest.approx(1070 / 60184)


def test_runner_refuses_without_seal(tmp_path):
    import run_eval
    with pytest.raises(SystemExit):
        run_eval.check_seal_or_exit(str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    import run_eval
    (tmp_path / "rows.jsonl").write_text("x")
    with pytest.raises(SystemExit):
        run_eval.refuse_existing(str(tmp_path))
