"""Evaluate a saved BIO head on a fixed synthetic split."""

import argparse
import json
from pathlib import Path

import torch

from .checkpoint import load_head
from .encoder import BATCH_SIZE, MODEL_ID, MODEL_REVISION, load_backbone
from .fixtures import make_splits, split_metadata
from .metrics import evaluate
from .predict import predict_texts
from .train import DATA_SEED, positive_int


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--head", type=Path, required=True)
    parser.add_argument("--split", choices=("validation", "test"), default="test")
    parser.add_argument("--threads", type=positive_int, default=4)
    args = parser.parse_args()

    torch.set_num_threads(args.threads)
    rows = make_splits(DATA_SEED)[args.split]
    try:
        tokenizer, encoder = load_backbone()
        head = load_head(args.head, encoder.config.hidden_size)
        predictions = []
        for start in range(0, len(rows), BATCH_SIZE):
            texts = [row.text for row in rows[start:start + BATCH_SIZE]]
            predictions.extend(predict_texts(texts, tokenizer, encoder, head))
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"평가 실패: {error}\n")

    print(json.dumps({
        "model": MODEL_ID,
        "revision": MODEL_REVISION,
        "data_seed": DATA_SEED,
        "split": args.split,
        "dataset": split_metadata({args.split: rows})[args.split],
        "metrics": evaluate(rows, predictions),
    }, indent=2))


if __name__ == "__main__":
    main()
