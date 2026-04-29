def split_text(text: str, limit: int = 3900) -> list[str]:
    """Split text into chunks that fit Telegram message limits."""

    if limit < 1:
        raise ValueError("limit must be at least 1")

    remaining = text.strip()
    if not remaining:
        return []

    chunks: list[str] = []
    current = ""

    for word in remaining.split():
        if len(word) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(word[index : index + limit] for index in range(0, len(word), limit))
            continue

        candidate = word if not current else f"{current} {word}"
        if len(candidate) <= limit:
            current = candidate
        else:
            chunks.append(current)
            current = word

    if current:
        chunks.append(current)

    return chunks
