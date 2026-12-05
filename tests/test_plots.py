"""Smoke tests for plotting: files get written, and bad windows are rejected."""
import pytest

from eval.plots import plot_day
from sim.run_day import build_market


@pytest.fixture(scope="module")
def history():
    market = build_market(seed=1, n_traders=10)
    market.run(300)
    return market.history_arrays()


def test_full_day_plot_is_written(history, tmp_path):
    out = tmp_path / "full.png"
    plot_day(history, str(out))
    assert out.exists() and out.stat().st_size > 1000


def test_zoomed_plot_is_written(history, tmp_path):
    out = tmp_path / "zoom.png"
    plot_day(history, str(out), window=(50, 150))
    assert out.exists() and out.stat().st_size > 1000


@pytest.mark.parametrize("window", [(-1, 10), (10, 10), (20, 10), (0, 10_000)])
def test_bad_windows_are_rejected(history, tmp_path, window):
    with pytest.raises(ValueError):
        plot_day(history, str(tmp_path / "x.png"), window=window)
