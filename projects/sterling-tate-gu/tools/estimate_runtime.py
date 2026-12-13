#!/usr/bin/env python3
"""Estimate duration from narration text; actual TTS timing remains authoritative."""
from __future__ import annotations
import argparse
from pathlib import Path

# Empirical Chapters 51–55 baseline: 22,591 Unicode codepoints / 1,706.48 s source.
DEFAULT_CHARS_PER_SECOND = 22591 / 1706.48

def fmt(seconds: float) -> str:
    total = round(seconds)
    return f'{total//3600:02d}:{(total%3600)//60:02d}:{total%60:02d}'

def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--text-file', type=Path)
    g.add_argument('--chars', type=int)
    ap.add_argument('--speed', type=float, default=1.15, help='Final playback multiplier')
    ap.add_argument('--chars-per-second', type=float, default=DEFAULT_CHARS_PER_SECOND)
    args = ap.parse_args()
    if args.speed <= 0 or args.chars_per_second <= 0: raise SystemExit('speed and chars-per-second must be positive')
    if args.text_file:
        text = args.text_file.read_text(encoding='utf-8')
        chars = len(text)
        words = len(text.split())
    else:
        chars = args.chars; words = None
    source = chars / args.chars_per_second
    final = source / args.speed
    print(f'Unicode characters: {chars:,}')
    if words is not None: print(f'Whitespace-delimited words: {words:,}')
    print(f'Empirical source-duration estimate: {source:.2f}s ({fmt(source)})')
    print(f'At {args.speed:g}x: {final:.2f}s ({fmt(final)})')
    print('Planning estimate only. Replace with measured TTS/audio-segment durations before rendering.')

if __name__ == '__main__': main()
