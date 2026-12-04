from functools import lru_cache

from tokenizers import Tokenizer


MAX_TOKENS = 220
CHUNK_OVERLAP = 35


@lru_cache(maxsize=1)
def get_tokenizer():
    tokenizer = Tokenizer.from_pretrained(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    tokenizer.no_truncation()
    tokenizer.no_padding()

    return tokenizer


def count_tokens(text: str) -> int:
    tokenizer = get_tokenizer()

    return len(
        tokenizer.encode(
            text,
            add_special_tokens=False
        ).ids
    )


def chunk_text(
    text: str,
    max_tokens: int = MAX_TOKENS,
    overlap: int = CHUNK_OVERLAP
) -> list[str]:

    if max_tokens <= 0 or not 0 <= overlap < max_tokens:
        raise ValueError("Invalid chunking configuration")

    text = text.strip()

    if not text:
        return []

    tokenizer = get_tokenizer()

    encoding = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    offsets = encoding.offsets
    total_tokens = len(encoding.ids)

    if total_tokens <= max_tokens:
        return [text]

    chunks = []
    start = 0

    while start < total_tokens:
        end = min(start + max_tokens, total_tokens)

        start_char = offsets[start][0]
        end_char = offsets[end - 1][1]

        chunk = text[start_char:end_char].strip()

        if chunk:
            chunks.append(chunk)

        if end == total_tokens:
            break

        start = end - overlap

    return chunks