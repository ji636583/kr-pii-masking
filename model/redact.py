"""Replace valid, non-overlapping typed spans with numbered tags."""

from .fixtures import KINDS, Span


def mask_text(text: str, spans: list[Span]) -> str:
    fragments = []
    counts = {kind: 0 for kind in KINDS}
    cursor = 0
    for span in sorted(spans):
        if span.kind not in counts or not cursor <= span.start < span.end <= len(text):
            raise ValueError("잘못되거나 서로 겹치는 탐지 구간이 있습니다.")

        counts[span.kind] += 1
        fragments.append(text[cursor:span.start])
        fragments.append(f"[{span.kind}_{counts[span.kind]}]")
        cursor = span.end

    fragments.append(text[cursor:])
    return "".join(fragments)
