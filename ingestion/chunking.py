from __future__ import annotations


def chunk_markdown(text: str, max_chars: int = 900) -> list[str]:
    raw_blocks = [block.strip() for block in text.split("\n\n") if block.strip()]
    chunks: list[str] = []
    current = ""
    for block in raw_blocks:
        if not current:
            current = block
            continue
        if len(current) + len(block) + 2 <= max_chars:
            current = f"{current}\n\n{block}"
        else:
            chunks.append(current)
            current = block
    if current:
        chunks.append(current)
    return chunks

