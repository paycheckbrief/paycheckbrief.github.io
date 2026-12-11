"""Text helpers shared by the generators."""


def shorten(text, limit):
    """Cut at a word boundary and mark the cut with an ellipsis.

    A hard character slice ends cards mid-word ("the Texas Constitutio"), which
    reads as broken software. If the text fits, it is returned unchanged.
    """
    text = ' '.join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rstrip()
    if ' ' in cut:
        cut = cut[:cut.rfind(' ')]
    cut = cut.rstrip(' ,;:-')
    return cut + '…'
