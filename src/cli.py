"""Interactive CLI for the HR Knowledge & Policy Assistant."""

import argparse
import json
from src.assistant import HRPolicyAssistant


def main():
    parser = argparse.ArgumentParser(description="Aarohan CloudTech HR Knowledge & Policy Assistant")
    parser.add_argument("--policies", default="policies", help="Path to policies directory")
    parser.add_argument("--query", "-q", help="Run a single query and exit")
    parser.add_argument("--json", action="store_true", help="Output raw JSON response")
    args = parser.parse_args()

    assistant = HRPolicyAssistant(args.policies)

    if args.query:
        resp = assistant.answer(args.query)
        if args.json:
            print(json.dumps(resp.to_dict(), indent=2))
        else:
            print(f"[{resp.tier} | {resp.mode}]")
            print(resp.answer)
            if resp.citations:
                print("\nSources:", ", ".join(resp.citations))
            print(f"\nNotice: {resp.disclosure}")
        return

    print("=== Aarohan CloudTech HR Policy Assistant (100% Offline) ===")
    print(f"Active policies loaded: {len(assistant.report.active_policies)} | "
          f"Superseded excluded: {len(assistant.report.excluded_policies)}")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            q = input("Employee > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q or q.lower() in {"exit", "quit"}:
            break
        resp = assistant.answer(q)
        print(f"\n[{resp.tier} | {resp.mode}]")
        print(resp.answer)
        if resp.citations:
            print("Sources:", " | ".join(resp.citations))
        print(f"Notice: {resp.disclosure}\n")


if __name__ == "__main__":
    main()
