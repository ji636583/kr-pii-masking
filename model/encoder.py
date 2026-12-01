"""Load and run the pinned KLUE-RoBERTa encoder on CPU."""

import torch
from transformers import AutoModel, AutoTokenizer

MODEL_ID = "klue/roberta-base"
MODEL_REVISION = "02f94ba5e3fcb7e2a58a390b8639b0fac974a8da"
BATCH_SIZE = 16


def load_backbone():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=MODEL_REVISION, use_fast=True)
    encoder = AutoModel.from_pretrained(
        MODEL_ID, revision=MODEL_REVISION, use_safetensors=True, add_pooling_layer=False,
    ).eval().requires_grad_(False)
    return tokenizer, encoder


@torch.no_grad()
def encode_texts(texts, tokenizer, encoder):
    inputs = tokenizer(
        texts, padding=True, return_offsets_mapping=True, return_tensors="pt",
    )
    offsets = [
        [tuple(offset) for offset in document]
        for document in inputs.pop("offset_mapping").tolist()
    ]
    config = encoder.config
    token_limit = config.max_position_embeddings - config.pad_token_id - 1
    if inputs["input_ids"].size(1) > token_limit:
        raise ValueError(f"입력을 {token_limit}개 이하의 토큰으로 나눠 주세요.")

    features = []
    for start in range(0, len(texts), BATCH_SIZE):
        batch = {key: value[start:start + BATCH_SIZE] for key, value in inputs.items()}
        features.append(encoder(**batch).last_hidden_state)
    return torch.cat(features), offsets
