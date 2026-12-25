"""Generate, validate or replay E2b from the repository root."""

from pathlib import Path

from eval.paired_archive import TrialArchive
from . import model
from .score import summarize

ROOT = Path(__file__).parent
archive = TrialArchive(ROOT, model, summarize)
verify = archive.verify
generate = archive.generate


if __name__ == "__main__":
    archive.main(__doc__)
