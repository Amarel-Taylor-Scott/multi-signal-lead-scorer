"""multi-signal-lead-scorer: 4-factor signal scorer and Computer-Use screen signal refinery."""

from .scoring import (
    clamp_unit,
    detect_tactics,
    load_scoring_grid,
    score_and_rank,
    score_lead_record,
)
from .screen_signal_refinery import (
    canonical_jcs_bytes,
    ingest_screen_signal_capture,
    jcs_sha256_hex,
    sanitize_screen_text,
    verify_signal_receipt,
)

__version__ = "0.2.0"

__all__ = [
    "clamp_unit",
    "detect_tactics",
    "load_scoring_grid",
    "score_lead_record",
    "score_and_rank",
    "canonical_jcs_bytes",
    "jcs_sha256_hex",
    "sanitize_screen_text",
    "ingest_screen_signal_capture",
    "verify_signal_receipt",
    "__version__",
]
