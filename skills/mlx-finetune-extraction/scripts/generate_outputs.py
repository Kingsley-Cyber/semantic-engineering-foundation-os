#!/usr/bin/env python3
"""Generate model outputs over a chat-format {messages:[sys,user,assistant]} JSONL.

For each example: feed system+user through the chat template (add_generation_prompt),
greedily decode the assistant turn with the LoRA adapter applied, and emit
{"output": <generated JSON str>, "ref": <reference assistant content>, "doc_id": i}.
Feed the result to eval.py for the strict-Pydantic scoring.
"""
import argparse, json
from mlx_lm import load
from mlx_lm.generate import generate
from mlx_lm.sample_utils import make_sampler


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter-path", default=None)
    ap.add_argument("--data", required=True, help="JSONL with {messages:[...]} per line")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--limit", type=int, default=0, help="0 = all")
    args = ap.parse_args()

    model, tokenizer = load(args.model, adapter_path=args.adapter_path)
    sampler = make_sampler(temp=0.0)  # greedy / deterministic

    lines = [l for l in open(args.data) if l.strip()]
    if args.limit:
        lines = lines[: args.limit]

    with open(args.out, "w") as fout:
        for i, line in enumerate(lines):
            msgs = json.loads(line)["messages"]
            ref = msgs[-1]["content"] if msgs[-1]["role"] == "assistant" else ""
            prompt_msgs = msgs[:-1] if ref else msgs
            prompt = tokenizer.apply_chat_template(
                prompt_msgs, add_generation_prompt=True, tokenize=False
            )
            out = generate(
                model, tokenizer, prompt,
                max_tokens=args.max_tokens, sampler=sampler, verbose=False,
            )
            fout.write(json.dumps({"output": out.strip(), "ref": ref, "doc_id": i}) + "\n")
            if (i + 1) % 25 == 0:
                print(f"  {i+1}/{len(lines)}", flush=True)
    print(f"wrote {len(lines)} outputs -> {args.out}")


if __name__ == "__main__":
    main()
