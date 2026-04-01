from __future__ import annotations

import json
from pathlib import Path

from src.agent import answer_compliance_question


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    result = answer_compliance_question(base_dir)
    processed_dir = base_dir / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    (processed_dir / "compliance_qna_report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

