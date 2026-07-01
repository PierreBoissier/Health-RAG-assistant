from common.chunking import split_into_chunks


def test_short_text_produces_single_chunk():
    chunks = split_into_chunks("Un seul petit paragraphe.", chunk_size=1800)
    assert len(chunks) == 1
    assert chunks[0].text == "Un seul petit paragraphe."


def test_long_text_is_split_with_overlap():
    para = "Phrase de test. " * 200  # long paragraph, well above chunk_size
    overlap = 50
    chunks = split_into_chunks(para, chunk_size=500, overlap=overlap)
    assert len(chunks) > 1
    # each chunk after the first should start with a slice that also appears
    # in the previous chunk, proving the overlap window was carried over
    for i in range(1, len(chunks)):
        assert chunks[i].text[:overlap] in chunks[i - 1].text


def test_multiple_paragraphs_are_grouped_until_chunk_size():
    text = "\n\n".join(["Paragraphe court."] * 5)
    chunks = split_into_chunks(text, chunk_size=1800)
    assert len(chunks) == 1
