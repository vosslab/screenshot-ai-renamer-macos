# Agent Orchestration

This project is essentially a pipeline of cooperating agents: OCR, two
vision-language captioners, and a text-only LLM that condenses everything into a
filename. This document explains how they coordinate so you can adjust prompts or
swap in new models confidently.

`docs/MODELS.md` is the authority for Mac hardware, accelerator, memory, model,
and native-runtime requirements. `screenshot_lib/model_catalog.py` owns caption model identities and machine-readable
requirements. `~/.config/local_model.txt` selects the shared Ollama filename model.

## Flow Overview

1. **Finder** - `screenshot-renamer.py` scans the target directory for macOS
   screenshots (`Screen*.png`).
2. **OCR Agent** - `screenshot_lib/extract_text.py` runs Tesseract to capture every bit of
   on-screen text. Its output is passed unchanged to downstream agents.
3. **Caption Agents** - `screenshot_lib/generate_caption.py` coordinates the
   modular caption backends:
   - `screenshot_lib/moondream_photon.py` runs Moondream 3.1 through Photon's
     native Metal runtime on Apple Silicon Macs with at least 24 GB of memory.
   - `vit-gpt2` produces literal summaries through PyTorch MPS and remains
     available when Photon cannot run.
   - Broken or unavailable caption backends are omitted; OCR and any other
     usable caption remain available to the filename model.
4. **Aggregator** - `_compose_caption_payload()` in `screenshot-renamer.py`
   merges OCR text and all captions, adding a model note that reminds the final
   LLM how to weigh Moondream vs. ViT-GPT2 if both are present.
5. **Filename Agent** - `screenshot_lib/intelligent_filename.py` sends the
   aggregated context through `screenshot_lib/filename_models.py`. Ollama with
   the model in `~/.config/local_model.txt` is the default. Apple's official `apple-fm-sdk` is a
   selectable provider. The existing filename policy enforces snake_case, a 64-character
   limit, neutral descriptors for people, and an extension-free model result.
6. **Actions** - `screenshot_lib/webp_output.py` encodes WebP quality 90, preserves
   source metadata, and uses ExifTool to write and read back OCR + captions. It
   publishes without overwriting existing files, then removes the PNG. The CLI
   reports size savings, per-image durations, and ETA.
7. **Nightly job** - `install_launchd.py` registers `run_nightly.py` at 22:30
   local time. It updates this project's runtime dependencies and configured
   model weights before processing. Update failures do not block a usable pipeline.

## Prompt Design

- **OCR block** contains the complete text Tesseract observed.
- **Caption block** contains one section per resolved backend (for example,
  "Moondream3.1 Photon caption" and "Vit Gpt2 caption"). This gives the filename agent richer
  context for ambiguous screenshots.
- **Model note** retains the established guidance that Moondream is richer while
  ViT-GPT2 is more literal.
- **Filename instructions** retain the existing intent-focused naming rules.
- **Output contract** asks the LLM to put its final slug in a `<filename>` XML
  element while allowing verbose reasoning outside it. The application prefers
  the XML value and retains the previous sanitizer as a compatibility fallback.

## Filename LLM

`screenshot_lib/model_catalog.py` owns model identities and requirements.
`screenshot_lib/filename_models.py` owns filename-provider behavior:

- `DEFAULT_FILENAME_BACKEND` selects `ollama` or `apple`.
- `QWEN_FILENAME_MODEL` selects the installed Ollama model identity.
- `FILENAME_MODEL_THINKING` remains enabled for filename generation.
- Filename requests allow the model to determine its full response length.
- Filename generation returns an extension-free slug; the output layer adds `.webp`.

`screenshot_lib/ollama_models.py` sends stable policy as a system message and the
task plus evidence as a user message. It disables streaming, keeps the thinking
trace separate, and returns the final answer content for XML extraction by
`screenshot_lib/intelligent_filename.py`.

`screenshot_lib/apple_models.py` uses Apple's official `apple_fm_sdk` module.
It checks system-model availability, opens a short-lived language-model session,
and returns unrestricted response text to the same XML extraction path.

## Extending the Agents

- **Add new captioners** as focused adapter modules under `screenshot_lib/`, then
  register their orchestration in `screenshot_lib/generate_caption.py`.
- **Customize filename model identity** in `~/.config/local_model.txt`.
  Keep provider selection and request behavior in
  `screenshot_lib/filename_models.py`; reserve the production CLI for frequent
  per-run choices.
- **Evaluate prompt changes** with `tests/e2e/e2e_filename_prompt_eval.py`
  before changing defaults.
- **Metadata** - if you add extra context, update `screenshot_lib/update_metadata.py` to
  embed it so Spotlight / Photos can search for it later.

Keep this file updated whenever the coordination logic changes; it's the quick
reference for anyone debugging or tuning the agent stack.

`install_models.py` exercises Photon and ViT-GPT2 before it deletes explicitly
retired project-model repositories, including the removed Moondream2 backend.
Keep the retired allowlist narrow; never purge unrelated Hugging Face models or
Ollama models.

Use latest stable dependencies, except the owner's temporary Torch 2.14 constraint
for the published Photon bridge. Remove that cap when the bridge supports current Torch. The Photon
adapter checks the native Torch bridge before loading weights or starting warmup.
An incompatible bridge follows the existing unavailable-captioner path. The Photon
adapter selects `mps:0` and the native decoder to avoid observed device-comparison
and CUDA-only generated-decoder failures. Validate changes with real inference.
`screenshot_lib/photon_mps_transfer.py` adds a process-local MPS token-readback wait
because Kestrel's non-CUDA completion event does not synchronize asynchronous copies.

## Human guidance

See [docs/HUMAN_GUIDANCE.md](docs/HUMAN_GUIDANCE.md) for durable model-provider
and installation preferences stated by the project owner.

## Coding Style
See Python coding style in docs/PYTHON_STYLE.md.
See Markdown style in docs/MARKDOWN_STYLE.md.
See repo style in docs/REPO_STYLE.md.
When making edits, document them in docs/CHANGELOG.md.
Agents may run programs in the tests folder, including smoke tests and pyflakes/mypy runner scripts.
Implement clear requested changes and continue through their verification.
Run tests after code changes and use focused documentation checks for documentation-only edits.

## Environment
Codex must run Python using `/opt/homebrew/opt/python@3.12/bin/python3.12` (use Python 3.12 only).
On this user's macOS (Homebrew Python 3.12), Python modules are installed to `/opt/homebrew/lib/python3.12/site-packages/`.
