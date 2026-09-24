from src.collect import collect_mode


def test_small_pages_keep_full_history_and_large_pages_start_at_the_cutoff():
    assert collect_mode(2500) == "full_history"
    assert collect_mode(2501) == "from_content_cutoff"
