# Llama-3.1-8B-Instruct__project-oracle_10: Customer-Message Triage

**Built with Llama**

A fine-tuned Llama 3.1 8B Instruct that reads a customer message for an online shop in Malaysia (English, Malay or mixed) and returns a structured triage record. Fine-tuned with QLoRA in Unsloth Studio and published as a Q4_K_M GGUF. See [why we chose QLoRA](#method-and-justification).

**Model:** [eliiii1/Llama-3.1-8B-Instruct__project-oracle_10 on Hugging Face](https://huggingface.co/eliiii1/Llama-3.1-8B-Instruct__project-oracle_10) (Q4_K_M GGUF, `Modelfile`, system prompt, licence files)

## Contents
- [Overview](#overview)
- [Results](#results)
- [Quick start](#quick-start)
- [Dataset](#dataset)
- [Training](#training)
- [Evaluation](#evaluation)
- [Repository structure](#repository-structure)
- [Limitations](#limitations)
- [License](#license)

## Overview
Shop support teams receive many messages in English, Malay and a mix of both. This model reads one message and returns the category of the problem, how urgent it is, and whether a person needs to handle it, so routine messages can be sorted automatically and urgent ones reach a human quickly. It was fine-tuned to return only the JSON record, in the right format, with labels that follow the course's triage rules.

**Input**
```
The courier cancelled my delivery slot without telling me.
```

**Output**
```json
{"category": "delivery", "urgency": "medium", "needs_human": false}
```

| Field | Values |
|---|---|
| `category` | delivery, refund_return, product_fault, payment_billing, account_access, general_enquiry |
| `urgency` | low, medium, high |
| `needs_human` | true, false |

## Results

### Course leaderboard (lecturer's benchmark)
Snapshot from 26 Nov 2026: rank 3 of 10, leaderboard model number 1795679437. The pass mark was 75% and this model passed.

| Measure | Result |
|---|---|
| Overall score | 76% |
| Change from the untuned base model | +45 points (untuned base about 31%) |
| Category | 93% |
| Urgency | 92% |
| needs_human recall | 85% |
| JSON only | 100% |
| Hard cases | 79% |

The untuned figure is the overall score minus the leaderboard's change value (76% − 45 = 31%). The leaderboard does not show the untuned model's per-field results.

### Our own 30 held-out test cases
15 standard and 15 hard cases, temperature 0, system prompt from [`data/system_prompt.txt`](data/system_prompt.txt).

| Model | All three correct | Category | Urgency | needs_human recall | JSON only |
|---|---|---|---|---|---|
| **This model** | 90% | 90% | 100% | 100% | 100% |

| Subset | Cases | All three correct |
|---|---|---|
| Standard | 15 | 93% |
| Hard (Malay, two issues, tone, an order inside the message) | 15 | 87% |

The model scored higher on our own 30 cases (90%) than on the lecturer's benchmark (76%). With only 30 cases, treat the lower, leaderboard figure as the more cautious estimate. We did not run the untuned model on our own 30 cases; the commands to do so are in [Evaluation](#evaluation).

The full tuned-model report is in [`results/report_tuned.md`](results/report_tuned.md), with the raw answers in [`results/predictions.jsonl`](results/predictions.jsonl).

## Quick start
The model needs its system prompt. Without it, it answers like a normal chatbot instead of returning JSON. Use the prompt in [`data/system_prompt.txt`](data/system_prompt.txt) and temperature 0.

### Option 1: Ollama, straight from Hugging Face
```bash
ollama run hf.co/eliiii1/Llama-3.1-8B-Instruct__project-oracle_10:Q4_K_M
```
Paste the prompt from `data/system_prompt.txt` as the system message, then send a customer message.

### Option 2: Ollama with the included Modelfile (system prompt and temperature 0 already set)
```bash
pip install -U huggingface_hub
hf download eliiii1/Llama-3.1-8B-Instruct__project-oracle_10 --local-dir triage-model
cd triage-model
ollama create triage -f Modelfile
ollama run triage "The courier cancelled my delivery slot without telling me."
```
`serving/Modelfile` in this repository is the same file. The GGUF itself is not stored on GitHub; download it from Hugging Face as above.

We tested the fine-tuned model in Unsloth Studio with the system prompt at temperature 0, on English and Malay messages, and it returned only valid JSON. The published Q4_K_M GGUF file itself was not separately tested.

### Requirements
| Option | Hardware | Tested version |
|---|---|---|
| Ollama | CPU or GPU, about 8 GB RAM or VRAM free for the 4.9 GB Q4_K_M file | Not recorded |

## Dataset

| Split | File | Examples | Source | Languages |
|---|---|---|---|---|
| Train | [`data/train_split_clean8.jsonl`](data/train_split_clean8.jsonl) | 514 | Class data plus AI-assisted examples | English, Malay, mixed |
| Validation | [`data/val_split_clean8.jsonl`](data/val_split_clean8.jsonl) | 81 | Same | Same |
| Test | 30 held-out cases (`E001` to `E030`), never used for training | 30 | Course test cases | English, Malay, mixed |

**Label distribution (training set)**

| Category | Count |
|---|---|
| delivery | 106 |
| payment_billing | 96 |
| product_fault | 84 |
| refund_return | 79 |
| general_enquiry | 76 |
| account_access | 73 |

| urgency: low | medium | high | needs_human: true | false |
|---|---|---|---|---|
| 129 | 247 | 138 | 220 | 294 |

**Format** (one JSON object per line, chat format used for training):
```json
{"conversations": [
  {"role": "system", "content": "<short triage instruction>"},
  {"role": "user", "content": "<customer message>"},
  {"role": "assistant", "content": "{\"category\": \"delivery\", \"urgency\": \"low\", \"needs_human\": false}"}
]}
```

- **Collection and labelling:** we started from the course's class data (`train_raw.jsonl` and `data_starter.xlsx`) and added further examples written with AI assistance in English, Malay and mixed language, following the course labelling rules. The AI-written labels were not individually reviewed by hand. The published files do not carry an id column, so our added rows cannot be separated from the class rows.
- **Cleaning:** duplicates and wrong labels were removed, and overlap between the splits and the test cases was prevented. [`scripts/make_splits.py`](scripts/make_splits.py) builds a stratified train/validation split from the class data, checks that no message is duplicated, appears in both splits or leaks from the test set, and writes the chat-format files. The final `*_clean8.jsonl` files also contain our additional examples and were cleaned further, so `make_splits.py` on its own does not regenerate them.
- **System prompts:** the training rows contain a short instruction ([`data/system_prompt_training.txt`](data/system_prompt_training.txt), the same JSON keys and labels). The detailed prompt in [`data/system_prompt.txt`](data/system_prompt.txt), which adds the urgency and escalation rules, is the one we used when testing and serving the model. Note that `make_splits.py` writes whatever is in `system_prompt.txt` into every training row.
- **Data licence:** class data (`train_raw.jsonl`, `data_starter.xlsx`) is course material, shared here as the course allows; it remains subject to the course's permissions. The rows we added are released under CC BY 4.0 (reuse with credit).

## Training

### Method and justification
**Chosen method:** QLoRA (4-bit base model with a LoRA adapter), supervised fine-tuning.

| Option considered | For | Against | Chosen? |
|---|---|---|---|
| Full fine-tuning | Updates every weight | Needs far more GPU memory and time for an 8B model; higher risk of overfitting 514 examples | No |
| LoRA (16-bit base) | Small adapter, fast | Uses more memory than 4-bit for the base model | No |
| QLoRA (4-bit base + LoRA) | Small adapter, low memory, trains in minutes on one GPU | Slight quality loss from 4-bit training | **Yes** |

We reasoned about these options; we only trained the QLoRA model.

**Why this method:** the task is narrow (a fixed JSON triage format) and our dataset is small (514 examples), so a LoRA adapter on the 8B model is enough to teach the output format and the labels. Loading the base model in 4-bit keeps memory use low, and training took about 3 minutes, so we could iterate quickly. The result is exported as a Q4_K_M GGUF so it runs easily in Ollama.

**Base model and why:** `unsloth/Llama-3.1-8B-Instruct`, an instruction-tuned model that already follows system prompts and supports multilingual text, which suits English and Malay messages.

**Evidence:** the tuned model scored 76% on the lecturer's benchmark, passing the 75% mark from an untuned base of about 31%, and 90% on our own 30 cases. We would choose differently with much more data, where full fine-tuning or a larger LoRA rank may be worth trying.

### Settings
| Setting | Value |
|---|---|
| Base model | unsloth/Llama-3.1-8B-Instruct |
| Method | QLoRA (LoRA rank 16, alpha 16, dropout 0) |
| Epochs / steps | 3 epochs, 195 steps |
| Learning rate | 2e-4 (warmup 3 steps, linear decay) |
| Batch size | 2 |
| Optimizer | AdamW 8-bit |
| Max sequence length | 2048 |
| Tool | Unsloth Studio |
| Hardware | NVIDIA GeForce RTX 4090 |
| Training time | about 3 minutes 13 seconds |

The full list is in [`config/training_settings.md`](config/training_settings.md).

### Training curves
| Training loss | Evaluation loss |
|---|---|
| ![Training loss](assets/train_loss.png) | ![Evaluation loss](assets/eval_loss.png) |

Training loss fell quickly in the first 40 steps and ended at 0.0025. Evaluation loss fell from about 0.07 at step 20 to under 0.02 at the end, with a small rise between steps 60 and 100, then stayed flat. The very low training loss on a small dataset means the model may be fitting its training data closely, so the held-out test results are the numbers to trust. A screenshot of the whole run is in [`assets/training_run.png`](assets/training_run.png).

### Reproduce
```bash
git clone https://github.com/elienigma/customer-message-triage.git
cd customer-message-triage
pip install -r requirements.txt
```
1. Data: use `data/train_split_clean8.jsonl` and `data/val_split_clean8.jsonl` (or build a split from the class data with `scripts/make_splits.py`).
2. Training: in Unsloth Studio, choose `unsloth/Llama-3.1-8B-Instruct`, method QLoRA, these two files as training and validation data, and the settings in [`config/training_settings.md`](config/training_settings.md).
3. Export: in the Export tab, choose the run and the last checkpoint, then GGUF with `Q4_K_M`.

## Evaluation
[`scripts/auto_eval.py`](scripts/auto_eval.py) sends every test message to a served model with the system prompt, at temperature 0, and scores the answers. It also needs `score.py`, which is in `scripts/`.

Serve the tuned model, then score it:
```bash
ollama create triage -f serving/Modelfile
python scripts/auto_eval.py --test data/eval.jsonl --ollama triage --out results
```

To compare with the untuned model on the same cases, score the base model first, then pass its predictions in:
```bash
ollama pull llama3.1:8b
python scripts/auto_eval.py --test data/eval.jsonl --ollama llama3.1:8b --out results_base
python scripts/auto_eval.py --test data/eval.jsonl --ollama triage --base-pred results_base/predictions.jsonl --out results
```

The report and predictions are in [`results/`](results/).

**Error analysis on our 30 cases** (3 of 30, all category):

| Message | Expected | Predicted | Likely reason |
|---|---|---|---|
| The checkout page on your site keeps freezing when I choose online banking. | general_enquiry | payment_billing | Mentions online banking, so it looks like a payment problem, but it is a website fault. |
| Dah kali ketiga saya call, parcel salah alamat tu masih tak dipulangkan kepada rider. | delivery | refund_return | Mentions returning a parcel, but the issue is a delivery to the wrong address. |
| Macam mana nak tukar kasut saiz 8 kepada saiz 9? | refund_return | general_enquiry | A how-to question about an exchange, which sits between the two categories. |

## Repository structure
```
.
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── assets/       loss graphs and a screenshot of the training run
├── config/       training settings
├── data/         training and validation data, system prompts, test cases
├── scripts/      data preparation and evaluation
├── serving/      Modelfile for Ollama
└── results/      predictions and reports
```

## Limitations
- **Missed escalations.** On the lecturer's benchmark, needs_human recall was 85%, so some messages that needed a person were not flagged. Keep a human in the loop. Our own 30 cases showed 100% recall, but that set is small.
- **Small own test set.** Only 30 cases, so one case is 3 points. A few points of difference is noise.
- **Weaker on hard cases.** Hard cases scored 79% on the leaderboard and 87% locally. Category is the weak spot on our own cases, especially Malay and messages that mention two topics.
- **Untuned comparison is limited.** We only have the untuned model's overall leaderboard score (about 31%), not its per-field results.
- **Needs its system prompt.** Without it the model answers in normal chat text instead of JSON. Other prompts are untested.
- **Overlapping labels.** Some categories are close (billing vs general enquiry, return vs delivery, exchange vs refund), so even a human labeller could disagree.
- **Training data is small and partly AI-written.** Only 514 examples, and the AI-written labels were not reviewed by hand, so rare phrasings, slang, other Malaysian languages or dialects, and long or multi-issue messages may be misclassified.
- **Quantised model.** Only the Q4_K_M GGUF is published, and it was not separately tested. 4-bit compression can slightly reduce quality compared with the full model.
- **Possible overfitting.** The very low final training loss on a small dataset means the model may have memorised patterns from the training data.
- **Not for decisions without human review.** A wrong urgency or `needs_human` answer could delay a customer who needs help. Keep a person in the loop for complaints, safety issues and legal threats, and do not send real customer data to the model without proper data handling.

## License
- Code: MIT (see [`LICENSE`](LICENSE)).
- Model: built on `unsloth/Llama-3.1-8B-Instruct` and subject to the [Llama 3.1 Community License](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/LICENSE). **Built with Llama.** The model name starts with "Llama", and the Hugging Face repository includes the licence and the `Notice` file.
- Data: class data remains subject to the course's permissions; the rows we added are CC BY 4.0.

## Acknowledgements
Our course instructors, Meta (Llama 3.1) and Unsloth.

## Authors
GitHub [@elienigma](https://github.com/elienigma) · Hugging Face [@eliiii1](https://huggingface.co/eliiii1) · Team Oracle
