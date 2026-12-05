from __future__ import annotations

import argparse
import json

from fraud_graph_arena.genie_emulator import LocalGenieEmulator


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic local Genie emulator for FGA")
    parser.add_argument("question")
    args = parser.parse_args()
    print(json.dumps(LocalGenieEmulator().ask(args.question).to_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
