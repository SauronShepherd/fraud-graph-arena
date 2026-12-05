from __future__ import annotations

import argparse
import json

from fraud_graph_arena.genie import GenieApplicationService, GenieRequest


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic local Genie emulator for FGA")
    parser.add_argument("question")
    args = parser.parse_args()
    response = GenieApplicationService().execute(GenieRequest(args.question))
    print(json.dumps(response.to_dict(), ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
