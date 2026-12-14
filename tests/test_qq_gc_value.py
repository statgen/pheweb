import math

import numpy as np
import pytest

from pheweb.load import qq


# Reference ratios from solving erfc(sqrt(x / 2)) = p for chi-square with 1 df.
@pytest.mark.parametrize('pval, quantile, expected', [
    (1e-16, 0.01, 10.394956411),
    (1e-50, 0.5, 493.22221066),
    # Exercise chi2.isf on the denominator (quantile) as well as the numerator.
    (1e-50, 1e-50, 1.0),
])
def test_gc_value_small_pvals(pval, quantile, expected):
    assert qq.gc_value(pval, quantile) == pytest.approx(expected, rel=1e-6)


@pytest.mark.parametrize('pval, expected', [
    (1e-44, 432.77093691),
    (1e-50, 493.22221066),
])
def test_gc_value_from_list_small_pvals(pval, expected):
    qvals = np.array([-math.log10(pval)], dtype=np.float32)
    assert qq.gc_value_from_list(qvals) == pytest.approx(expected, rel=1e-6)


def test_qq_preserves_small_positive_pval(capsys):
    variants = np.array([(50,), (0.3,), (0.1,)], dtype=[('qval', np.float32)])
    result = qq.make_qq_unstratified(variants, include_qq=False)
    assert result['gc_lambda']['0.001'] == pytest.approx(20.723, rel=1e-4)
    assert 'WARNING: got gc_value' not in capsys.readouterr().out


def test_qq_still_omits_zero_pval(capsys):
    # get_maf_qval_pairs uses 1000 for a p-value of zero.
    assert qq.gc_value(0.0, 0.5) == math.inf
    assert qq.gc_value_from_list([1000.0]) == math.inf
    variants = np.array([(1000,), (0.3,), (0.1,)], dtype=[('qval', np.float32)])
    result = qq.make_qq_unstratified(variants, include_qq=False)
    assert '0.5' in result['gc_lambda']
    assert '0.001' not in result['gc_lambda']
    assert 'WARNING: got gc_value' in capsys.readouterr().out
