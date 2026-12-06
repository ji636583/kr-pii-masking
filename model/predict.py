"""Predict typed spans from a UTF-8 document using a saved BIO head."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

import torch

from .checkpoint import load_head
from .encoder import encode_texts, load_backbone
from .metrics import decode
from .redact import mask_text
from .train import positive_int


@torch.no_grad()
def predict_texts(texts, tokenizer, encoder, head):
    features, offsets = encode_texts(texts, tokenizer, encoder)
    predictions = head(features).argmax(dim=-1).tolist()
    return [decode(ids, positions) for ids, positions in zip(predictions, offsets, strict=True)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", type=Path, required=True)
    parser.add_argument("--input", type=Path, help="UTF-8 텍스트 파일. 생략하면 표준 입력 사용")
    parser.add_argument("--threads", type=positive_int, default=4)
    parser.add_argument("--mask", action="store_true", help="마스킹된 텍스트 출력")
    args = parser.parse_args()

    torch.set_num_threads(args.threads)
    try:
        text = args.input.read_bytes().decode("utf-8") if args.input else sys.stdin.buffer.read().decode("utf-8")
        tokenizer, encoder = load_backbone()
        head = load_head(args.head, encoder.config.hidden_size)
        spans, = predict_texts([text], tokenizer, encoder, head)
        output = {"spans": [asdict(span) for span in spans]}
        if args.mask:
            output["masked_text"] = mask_text(text, spans)
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"탐지 실패: {error}\n")

    print(json.dumps(output))


if __name__ == "__main__":
    main()
