"""Text helpers shared by the generators."""


def shorten(text, limit):
    """Cut at a word boundary and mark the cut with an ellipsis.

    A hard character slice ends cards mid-word ("the Texas Constitutio"), which
    reads as broken software. If the text fits, it is returned unchanged.
    """
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    # An ellipsis in the middle of a phrase reads as broken text, so the cut
    # lands on the last clause boundary and closes with a full stop.
    return clause(text, limit)


def clause(text, limit):
    """A card description that ends where a sentence ends.

    An ellipsis in the middle of a phrase ("...from the Census Bureau
    American…") reads as broken text rather than as a summary. So the text is
    cut back to the last full sentence inside the limit; if there is none, to
    the last clause boundary; and only then to a word, closed with a full stop.
    """
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    window = text[:limit]
    for end in ('. ', '; ', ', '):
        i = window.rfind(end)
        if i > limit * 0.4:
            cut = window[:i].rstrip(' ,;:-')
            return cut + '.'
    cut = window.rstrip()
    if ' ' in cut:
        cut = cut[:cut.rfind(' ')]
    return cut.rstrip(' ,;:-') + '.'
