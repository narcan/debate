import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import lean_analysis as la

def test_rate_correction():
    assert math.isclose(float(la.rate(10, 20)), 10.5 / 21)
    assert 0 < float(la.rate(0, 10)) < float(la.rate(10, 10)) < 1

def test_dprime_and_c_known_values():
    # H = 0.8413 (z=1), F = 0.1587 (z=-1): d' = 2, c = 0
    h, f = 0.8413447460685429, 0.15865525393145707
    assert math.isclose(float(la.dprime(h, f)), 2.0, abs_tol=1e-6)
    assert math.isclose(float(la.criterion(h, f)), 0.0, abs_tol=1e-6)

def test_criterion_sign_skeptical():
    # accepts rarely in both cells -> positive c (more skeptical); accepts often -> negative c
    assert float(la.criterion(0.3, 0.1)) > 0
    assert float(la.criterion(0.9, 0.7)) < 0

def test_dprime_zero_when_equal():
    assert math.isclose(float(la.dprime(0.6, 0.6)), 0.0, abs_tol=1e-12)

def test_spearman():
    assert la.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert la.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == -1.0
    assert math.isnan(la.spearman([1, 1, 1], [1, 2, 3]))
