from followthelyrics.lyrics import analysis


def on_prepare_lyrics(lines):
    analysis.mark_chorus(lines)
