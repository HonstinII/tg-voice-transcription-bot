from app.utils.text_splitter import split_text


def test_split_text_keeps_short_text_as_single_chunk():
    assert split_text("hello", limit=10) == ["hello"]


def test_split_text_splits_long_text_without_exceeding_limit():
    chunks = split_text("alpha beta gamma delta", limit=12)

    assert chunks == ["alpha beta", "gamma delta"]
    assert all(len(chunk) <= 12 for chunk in chunks)


def test_split_text_handles_single_long_word():
    chunks = split_text("abcdefghijklmnop", limit=5)

    assert chunks == ["abcde", "fghij", "klmno", "p"]
    assert all(len(chunk) <= 5 for chunk in chunks)
