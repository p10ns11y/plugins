---
name: local-open-weights
description: >-
  use this when installing or checking the pinned local open-weight models on
  box, mac-mini, or laptop-1, including a new machine or a new account, and
  when a caller must stay on the local model until the user says yes
---

# Local open weights

Install the pinned models, check every file, then run one small check per model. The scripts own the steps.

## When to use

A new machine or account needs the same local models that were checked on box, mac-mini, and laptop-1.

## Profiles

| Profile | Models | Default target |
|---|---|---|
| light-services | MiniCPM5-2B Q4_K_M, harrier-oss-v1-0.6b, multilingual reranker, PaddleOCR-VL-1.8 GGUF, Swedish speech | mac-mini |
| cpu-box | MiniCPM, harrier, the reranker, and speech | box |
| heavy-laptop | Ornith-1.5-9B and Hence-mini 4B, plus Gemma 4 12B when memory is at least 22 GiB | laptop-1 |

Speech on box and laptop-1 is `KlangAI/pianissimo-sv-onnx` at `63730c6021234f26b9bbae9a07a04fec39e7a52e` with onnx-asr 0.13.0. On mac-mini it is `KlangAI/pianissimo-sv-mlx-8bit` at `7b4d528bfb7ce3c66e2a187904f8d86ac39bc6de` with mlx 0.32.5 and parakeet-mlx 0.5.2. The reranker on mac-mini is the fp32 ONNX file. box and laptop-1 use the quantised ONNX file.

Ornith and Gemma have no official GGUF. The heavy profile quantises them on the machine from the official safetensors. Hence-mini uses the official Q4_K_M GGUF. Gemma is `google/gemma-4-12B-it`.

## Steps

1. Pick `--target box`, `mac-mini`, or `laptop-1`. The default profile follows the target. Set `--profile` to override it.
2. Run [scripts/install.sh](scripts/install.sh). Weights go under `$HOME/models/local-open-weights`. The run stops if free disk would drop below 10 GiB.
3. Run [scripts/verify.sh](scripts/verify.sh). On a machine under 20 GiB it runs one model at a time. Each model gets pass or fail and seconds in `MANIFEST.md`.
4. Optional layout file for PaddleOCR-VL: `--with-layout`. It is the paddle-format PP-DocLayoutV4 file, hash-pinned, and the letter check does not need it.

Linux torch is the CPU-only wheel from `https://download.pytorch.org/whl/cpu`, using [requirements-linux.lock.txt](requirements-linux.lock.txt), a hashed lock installed with `--require-hashes`. mac-mini uses [requirements-mac.txt](requirements-mac.txt), a hashed lock of the full set, including MPS torch and onnxruntime 1.32.0. The speech clip uses [requirements-piper.lock.txt](requirements-piper.lock.txt).

## Checks the scripts enforce

- Official repos, pinned revisions, and each file's LFS sha256 or git blob sha1.
- safetensors, GGUF, and ONNX only. `KlangAI/pianissimo-sv` is refused because it ships only a `.nemo` torch pickle.
- A safetensors header must parse. A GGUF file must start with the magic bytes. An ONNX graph must use standard domains only, with no custom domain and no external data.
- picklescan and modelscan still run. They skip safetensors, GGUF, and ONNX, so the format checks above are required.
- `trust_remote_code` stays off. Repo Python is not downloaded.
- Download is anonymous. A 401 stops the run. The token file is not edited.
- Servers bind to `127.0.0.1`. No public tunnel. No autostart unless `--autostart` is passed. No root.

## Callers

Plain code first, then the local model. A cloud model needs a yes for that call. OCR of a letter stays on this machine unless the user says yes for that letter.

Every MiniCPM request sends `chat_template_kwargs` with `enable_thinking` false. Without that it returns empty JSON.

llama.cpp is the official b13171 archive: CPU on box, Vulkan on laptop-1, Metal on mac-mini. The checked mac-mini used Homebrew's Metal build; the script installs the official archive so the sha256 can be checked.

## Verify

| Model | Check |
|---|---|
| MiniCPM | JSON object `{"city":"Stockholm"}` |
| harrier | Swedish and English sentences score closer than an unrelated sentence |
| reranker | the Sweden passage ranks above two others |
| PaddleOCR | letters å, ä, and ö from [fixtures/letters.png](fixtures/letters.png) |
| speech | a short Swedish clip contains "svenska" |
| heavy profile | a short completion comes back |

## Done when

`MANIFEST.md` lists every file hash and a pass or fail with seconds for each installed model. Weights are read-only.
