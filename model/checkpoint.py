"""Read and write portable BIO head weights."""

from contextlib import suppress
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from safetensors import SafetensorError, safe_open
from safetensors.torch import save
from torch import nn

from .encoder import MODEL_ID, MODEL_REVISION
from .metrics import TAGS

METADATA = {
    "version": "1",
    "model": MODEL_ID,
    "revision": MODEL_REVISION,
    "tags": json.dumps(TAGS),
}


def save_head(head: nn.Linear, path: Path):
    data = save(head.state_dict(), metadata=METADATA)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        staging = Path(temporary.name)
    try:
        staging.write_bytes(data)
        os.link(staging, path)
    finally:
        with suppress(FileNotFoundError):
            staging.unlink()


def load_head(path: Path, hidden_size: int) -> nn.Linear:
    try:
        with safe_open(path, framework="pt", device="cpu") as artifact:
            if artifact.metadata() != METADATA:
                raise ValueError("이 인코더와 호환되는 BIO 분류기 파일이 필요합니다.")
            weights = {key: artifact.get_tensor(key) for key in artifact.keys()}
    except SafetensorError as error:
        raise ValueError("올바른 safetensors 분류기 파일이 필요합니다.") from error

    head = nn.Linear(hidden_size, len(TAGS))
    head.load_state_dict(weights)
    return head.eval()
