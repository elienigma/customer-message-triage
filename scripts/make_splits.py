import json
import re
from collections import defaultdict
import pandas as pd


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", re.sub(r"\s+", " ", str(text).lower())).strip()


def to_chat_line(item: dict, sys_prompt: str) -> str:
    payload = {
        "conversations": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": item["message"]},
            {
                "role": "assistant",
                "content": json.dumps(
                    {
                        "category": item["category"],
                        "urgency": item["urgency"],
                        "needs_human": item["needs_human"],
                    }
                ),
            },
        ]
    }
    return json.dumps(payload, ensure_ascii=False)


def main():
    with open("train_raw.jsonl", encoding="utf-8") as f:
        train_raw = [json.loads(line) for line in f if line.strip()]

    with open("test_raw.jsonl", encoding="utf-8") as f:
        test_raw = [json.loads(line) for line in f if line.strip()]

    df_starter = pd.read_excel("data_starter.xlsx", sheet_name="data_starter")

    with open("system_prompt.txt", encoding="utf-8") as f:
        sys_prompt = f.read().strip()

    test_norms = {norm(r["message"]) for r in test_raw}

    combined = []
    for r in train_raw:
        combined.append(
            {
                "id": str(r["id"]).strip(),
                "message": str(r["message"]).strip(),
                "category": str(r["category"]).strip(),
                "urgency": str(r["urgency"]).strip(),
                "needs_human": bool(r["needs_human"]),
            }
        )

    for _, r in df_starter.iterrows():
        combined.append(
            {
                "id": str(r["id"]).strip(),
                "message": str(r["message"]).strip(),
                "category": str(r["category"]).strip(),
                "urgency": str(r["urgency"]).strip(),
                "needs_human": bool(r["needs_human"]),
            }
        )

    # Stratified split (~14.5% validation -> 31 val, 176 train)
    strata = defaultdict(list)
    for item in sorted(combined, key=lambda x: (x["category"], x["needs_human"], x["urgency"], x["id"])):
        strata[(item["category"], item["needs_human"])].append(item)

    train_split = []
    val_split = []

    for key in sorted(strata.keys()):
        group = strata[key]
        val_count = max(1, round(len(group) * 0.145)) if len(group) >= 4 else 0
        if val_count > 0:
            step = len(group) / val_count
            val_indices = {min(len(group) - 1, int(i * step + step / 2)) for i in range(val_count)}
            while len(val_indices) < val_count:
                for idx in range(len(group)):
                    if idx not in val_indices:
                        val_indices.add(idx)
                        break
        else:
            val_indices = set()

        for idx, item in enumerate(group):
            if idx in val_indices:
                val_split.append(item)
            else:
                train_split.append(item)

    train_split = sorted(train_split, key=lambda x: (x["id"].startswith("S"), x["id"]))
    val_split = sorted(val_split, key=lambda x: (x["id"].startswith("S"), x["id"]))

    # Safety checks: no internal duplicates, no train/val overlap, no test leakage
    tr_norms = {norm(x["message"]) for x in train_split}
    va_norms = {norm(x["message"]) for x in val_split}
    assert len(tr_norms) == len(train_split), "Duplicate messages found in train split"
    assert len(va_norms) == len(val_split), "Duplicate messages found in val split"
    assert len(tr_norms & va_norms) == 0, "Overlap found between train and val splits"
    assert len(tr_norms & test_norms) == 0, "Test leakage found in train split"
    assert len(va_norms & test_norms) == 0, "Test leakage found in val split"

    with open("train_split_formatted.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for item in train_split:
            f.write(to_chat_line(item, sys_prompt) + "\n")

    with open("val_split_formatted.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for item in val_split:
            f.write(to_chat_line(item, sys_prompt) + "\n")

    print(f"Wrote {len(train_split)} rows to train_split_formatted.jsonl")
    print(f"Wrote {len(val_split)} rows to val_split_formatted.jsonl")


if __name__ == "__main__":
    main()