from __future__ import annotations

import json

from vis.model import AnalysisReport


def to_json(report: AnalysisReport, *, indent: int = 2) -> str:
    return json.dumps(report.model_dump(mode="json"), indent=indent)
