# Code architecture

## Overview

This Python 3.12 application runs on Apple Silicon. It scans a folder for macOS
screenshot PNGs, extracts text and visual evidence, and asks a local language
model to propose filenames. Live processing publishes named WebPs with embedded
OCR and caption metadata. Dry runs preview proposed changes.
[screenshot-renamer.py](../screenshot-renamer.py), [MODELS.md](MODELS.md).

[install_models.py](../install_models.py) installs the runtime dependencies and
checks both caption backends with real inference. [install_launchd.py](../install_launchd.py)
registers a daily 22:30 user job. [run_nightly.py](../run_nightly.py) updates the
Homebrew tools, Python dependencies, and model weights before launching the
renamer in a fresh interpreter. The processing attempt proceeds after update failures.

## Major components

| Component | Responsibility |
| --- | --- |
| [screenshot_lib/extract_text.py](../screenshot_lib/extract_text.py) | Open images with Pillow and extract text through Tesseract. |
| [screenshot_lib/model_catalog.py](../screenshot_lib/model_catalog.py) | Define model identities, caption runtime requirements, and image size limits. |
| [screenshot_lib/generate_caption.py](../screenshot_lib/generate_caption.py) | Dispatch captions to Moondream 3.1 on Photon Metal or ViT-GPT2 on PyTorch MPS. |
| [screenshot_lib/moondream_photon.py](../screenshot_lib/moondream_photon.py) and [screenshot_lib/photon_mps_transfer.py](../screenshot_lib/photon_mps_transfer.py) | Adapt the Photon runtime and synchronize GPU-to-CPU token readback. |
| [screenshot_lib/caption_quality.py](../screenshot_lib/caption_quality.py) | Reject empty, overlong, and repetitive captions. |
| [screenshot_lib/intelligent_filename.py](../screenshot_lib/intelligent_filename.py) | Build the filename prompt and normalize the model's reply to a filename slug. |
| [screenshot_lib/filename_models.py](../screenshot_lib/filename_models.py) | Select the [Ollama adapter](../screenshot_lib/ollama_models.py) or the [Apple Foundation Models adapter](../screenshot_lib/apple_models.py). |
| [screenshot_lib/webp_output.py](../screenshot_lib/webp_output.py) | Encode and verify WebPs, preserve source metadata, and publish without replacing existing files. |
| [screenshot_lib/update_metadata.py](../screenshot_lib/update_metadata.py) | Use ExifTool to write OCR and captions and verify the saved values. |

## Data flow

1. The CLI discovers pending PNGs with screenshot-style names in the selected
   folder. It skips filenames that already match the output pattern and screens
   out tiny captures.
2. Tesseract extracts text from each image. The captioner loads available models
   once per run and requests independent captions. If a model fails, the remaining
   captions and OCR can still supply the filename evidence.
3. The filename prompt combines OCR with the available captions and model guidance.
   Ollama is the default provider and uses the shared model preference with
   thinking enabled. The Apple provider uses the OS-managed model.
   [INSTALL.md](INSTALL.md#shared-local-model).
4. The response parser extracts the `<filename>` element when present, then
   normalizes the result to an extension-free snake_case slug. The CLI combines
   the slug with the screenshot date. [screenshot_lib/xml_response.py](../screenshot_lib/xml_response.py).
5. Live processing encodes a temporary WebP at quality 90, writes and reads back
   its metadata, and verifies that it decodes at the original dimensions. The
   output module publishes through an exclusive hard link, adding a numbered
   suffix on collision. It removes the processed PNG after publication.
   [screenshot_lib/webp_output.py](../screenshot_lib/webp_output.py).

## Extension points

- Implement caption backends through
  [screenshot_lib/generate_caption.py](../screenshot_lib/generate_caption.py).
  Keep model identities and hardware requirements in
  [screenshot_lib/model_catalog.py](../screenshot_lib/model_catalog.py).
- Change naming rules in
  [screenshot_lib/intelligent_filename.py](../screenshot_lib/intelligent_filename.py)
  and provider selection in
  [screenshot_lib/filename_models.py](../screenshot_lib/filename_models.py).
- Add embedded metadata fields in
  [screenshot_lib/update_metadata.py](../screenshot_lib/update_metadata.py).

## Known gaps

- Measure unified-memory use and end-to-end latency on 32 GB and 36 GB Macs with
  Moondream 3.1 and the selected Ollama model loaded together.
- Verify the optional Apple provider on a clean macOS setup. The adapter imports
  its SDK, and its dependency is commented out in
  [pip_requirements.txt](../pip_requirements.txt).
