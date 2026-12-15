"""Fetch the pinned public IBM dataset, without replacing local edits."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

REVISION = "6cac1315cf324030e0715ce7391097a9bf97195f"
URL = (
    "https://raw.githubusercontent.com/treselle-systems/customer_churn_analysis/"
    f"{REVISION}/WA_Fn-UseC_-Telco-Customer-Churn.csv"
)
DIGEST = "16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91"
TARGET = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
)


def verify(content: bytes) -> None:
    if sha256(content).hexdigest() != DIGEST:
        raise ValueError(
            "CSV checksum mismatch. Check the source; no file was replaced."
        )


def main() -> None:
    if TARGET.exists():
        verify(TARGET.read_bytes())
        print("Local IBM sample verified.")
        return

    with urlopen(URL, timeout=45) as response:
        content = response.read()
    verify(content)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    # Publish complete bytes only. A concurrent download must not clobber local edits.
    with TemporaryDirectory(dir=TARGET.parent) as staging:
        candidate = Path(staging) / TARGET.name
        candidate.write_bytes(content)
        try:
            TARGET.hardlink_to(candidate)
        except FileExistsError:
            verify(TARGET.read_bytes())
    print("IBM sample downloaded and verified.")


if __name__ == "__main__":
    main()
