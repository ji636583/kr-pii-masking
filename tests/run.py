"""Run model-data and browser-rule tests using local runtimes."""

from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    if sys.version_info < (3, 10):
        sys.exit("Python 3.10 이상이 필요합니다.")
    node = shutil.which("node")
    if node is None:
        sys.exit("Node.js 18 이상을 설치해 주세요.")
    version = subprocess.check_output([node, "--version"], text=True).strip()
    if int(version.lstrip("v").split(".")[0]) < 18:
        sys.exit("Node.js 18 이상이 필요합니다.")

    python_suite = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
    node_suite = [node, "--test", "tests/masking.test.mjs"]
    model = subprocess.run(python_suite, cwd=ROOT)
    web = subprocess.run(node_suite, cwd=ROOT)
    return model.returncode or web.returncode


if __name__ == "__main__":
    sys.exit(main())
