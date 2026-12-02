"""Fit a linear BIO head on frozen KLUE-RoBERTa Base CPU features."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path

import torch
from torch import nn

from .checkpoint import save_head
from .encoder import BATCH_SIZE, MODEL_ID, MODEL_REVISION, encode_texts, load_backbone
from .fixtures import Sample, make_splits, split_metadata
from .metrics import TAGS, decode, evaluate, token_labels

DATA_SEED = 5090


@dataclass
class EncodedSplit:
    features: torch.Tensor
    labels: torch.Tensor
    offsets: list[list[tuple[int, int]]]
    unaligned_spans: int


def encode(rows: list[Sample], tokenizer, encoder) -> EncodedSplit:
    features, offsets = encode_texts([row.text for row in rows], tokenizer, encoder)
    alignments = [
        token_labels(row.gold, positions)
        for row, positions in zip(rows, offsets, strict=True)
    ]
    labels, unaligned = zip(*alignments, strict=True)

    return EncodedSplit(features, torch.tensor(labels), offsets, sum(unaligned))


def fit_head(train: EncodedSplit, hidden_size: int, epochs: int, seed: int):
    head = nn.Linear(hidden_size, len(TAGS))
    optimizer = torch.optim.AdamW(head.parameters(), lr=0.008)
    criterion = nn.CrossEntropyLoss(weight=torch.tensor([1.0] + [2.0] * (len(TAGS) - 1)))
    shuffler = torch.Generator().manual_seed(seed)
    epoch_losses = []

    for _ in range(epochs):
        losses = []
        batches = torch.randperm(len(train.labels), generator=shuffler).split(BATCH_SIZE)
        for indices in batches:
            optimizer.zero_grad()
            logits = head(train.features[indices])
            loss = criterion(logits.flatten(0, 1), train.labels[indices].flatten())
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        epoch_losses.append(sum(losses) / len(losses))

    return head.eval(), epoch_losses


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected an integer greater than zero")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=positive_int, default=1)
    parser.add_argument("--seed", type=int, default=5090)
    parser.add_argument("--threads", type=positive_int, default=4)
    parser.add_argument("--limit-per-split", type=positive_int)
    parser.add_argument("--head-output", type=Path, help="새 safetensors 분류기 파일 경로")
    args = parser.parse_args()
    if args.head_output and args.head_output.exists():
        parser.error(f"이미 파일이 있습니다: {args.head_output}")

    torch.set_num_threads(args.threads)
    torch.manual_seed(args.seed)
    splits = make_splits(DATA_SEED)
    rows = {name: splits[name][:args.limit_per_split] for name in ("train", "validation")}

    tokenizer, encoder = load_backbone()
    train = encode(rows["train"], tokenizer, encoder)
    validation = encode(rows["validation"], tokenizer, encoder)
    head, epoch_losses = fit_head(train, encoder.config.hidden_size, args.epochs, args.seed)

    with torch.no_grad():
        predictions = head(validation.features).argmax(dim=-1).tolist()
    spans = [
        decode(ids, offsets)
        for ids, offsets in zip(predictions, validation.offsets, strict=True)
    ]

    if args.head_output:
        try:
            save_head(head, args.head_output)
        except OSError as error:
            parser.exit(1, f"분류기 저장 실패: {error}\n")

    print(json.dumps({
        "model": MODEL_ID,
        "revision": MODEL_REVISION,
        "data_seed": DATA_SEED,
        "head_seed": args.seed,
        "splits": split_metadata(rows),
        "unaligned_spans": {
            "train": train.unaligned_spans,
            "validation": validation.unaligned_spans,
        },
        "mean_batch_loss_by_epoch": epoch_losses,
        "validation": evaluate(rows["validation"], spans),
    }, indent=2))


if __name__ == "__main__":
    main()
