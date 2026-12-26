from src.config import BENCHMARK, INSTRUMENTS, NAMES, YAHOO_SYMBOLS


def test_two_distinct_instruments_and_one_benchmark():
    assert len(set(INSTRUMENTS)) == 2
    assert BENCHMARK not in INSTRUMENTS


def test_aapl_is_excluded():
    assert "AAPL" not in YAHOO_SYMBOLS.values()


def test_every_series_has_a_name_and_a_symbol():
    series = {*INSTRUMENTS, BENCHMARK}
    assert set(NAMES) == series
    assert set(YAHOO_SYMBOLS) == series
