from __future__ import annotations

import argparse
import json

from runtime.agent_app import invoke
from runtime.schemas import PMSRequest


DEFAULT_QUERY = (
    "Is there a safety signal for battery overheating in Infusion Pump X200?"
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the PMS safety signal demo.")
    parser.add_argument("--query", default=DEFAULT_QUERY)
    parser.add_argument("--device-name", default="Infusion Pump X200")
    parser.add_argument("--issue", default="battery overheating")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of markdown.")
    args = parser.parse_args()

    response = invoke(
        PMSRequest(
            query=args.query,
            device_name=args.device_name,
            issue=args.issue,
        )
    )
    if args.json:
        print(json.dumps(response.__dict__, indent=2))
    else:
        print(response.report_markdown)


if __name__ == "__main__":
    main()

