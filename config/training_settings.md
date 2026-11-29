# Training settings (Unsloth Studio, run `oracle_10`)

| Setting | Value |
|---|---|
| Base model | unsloth/Llama-3.1-8B-Instruct |
| Method | QLoRA (4-bit base, LoRA adapter), variant `lora` |
| Epochs | 3 |
| Steps | 195 (max steps 0, so the run follows the epochs) |
| Batch size | 2 |
| Learning rate | 0.0002 (warmup 3 steps, linear decay to 1.04e-6 at the last step) |
| Optimizer | AdamW 8-bit |
| Context length | 2048 |
| LoRA rank | 16 |
| LoRA alpha | 16 |
| LoRA dropout | 0 |
| Hardware | NVIDIA GeForce RTX 4090 |
| Training time | 3 min 13 s (about 1.01 steps/s) |
| Tokens processed | 231,903 |
| Final training loss | 0.0025 |
| Final gradient norm | 0.179 |

Screenshots of the run are in `assets/`.

Export: GGUF, quantisation Q4_K_M, pushed to Hugging Face with the Studio Export tab.
