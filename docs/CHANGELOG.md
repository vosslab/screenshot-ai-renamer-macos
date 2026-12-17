# Changelog

## 2026-12-17

### Behavior or Interface Changes

- Read the Ollama filename model from `~/.config/local_model.txt` for screenshot processing
  and nightly model updates.

## 2026-12-14

### Additions and New Features

- Add the root-level `single-image-caption.py` command to emit separate Moondream and ViT-GPT2
  captions and Tesseract OCR as JSON. Expose the same captioning code to batch callers
  so they can reuse loaded models.

### Fixes and Maintenance

- Allow archive batches to load Moondream Photon and ViT-GPT2 in separate
  processes. Retain already saved captions from the other backend while each
  process records its selected backend and OCR.
- Refresh the architecture and file map from tracked source files. Correct the
  Graphify script path and document the caption runtime and WebP publication flow.

## 2026-11-11

### Fixes and Maintenance
- Synchronize Photon GPU-to-CPU token transfers before the scheduler consumes
  them. Kestrel's no-op MPS completion event allowed stale IDs to cause empty,
  truncated, or duplicated captions. Apply a narrow process-local transfer adapter
  without modifying installed package files or compiling upstream code.
- Use greedy Photon visual generation with up to 192 tokens. Stochastic
  screenshot captions sometimes looped through the same log description until
  the existing length or repetition quality checks rejected them.
- Check the native Kestrel MPS bridge before Photon loads weights or starts
  warmup, so an unsupported Torch version follows the existing caption fallback
  without scheduler and warmup tracebacks.
- Validate real Photon Metal and ViT-GPT2 MPS inference after installing the
  published Torch 2.14.1 wheel; existing Torchvision 0.29.2 works with both.
- After the transfer fix and greedy generation, pass five generated-image
  captions, five captions of the reported log screenshot, and two custom visual
  queries through the production adapter in one fresh process. Keep screenshots unchanged.
- Synchronized shared style guides, tests, and repository support files from the starter template.

### Decisions and Failures
- Torch 2.15.0 exceeds the supported minors in the latest bridge wheel (0.1.2).
  At the owner's request, temporarily constrain Torch to the latest 2.14 release
  so setup and nightly upgrades preserve Photon compatibility. Remove the cap
  when an upstream bridge wheel supports current Torch. Do not compile upstream code.

## 2026-10-29

### Behavior or Interface Changes
- Read the filename model from `~/bin/local-model.txt`, shared with Maia and
  local-llm-wrapper, so future model upgrades need one preference edit.

## 2026-10-22

### Additions and New Features
- Add a small nightly runner and LaunchAgent installer for daily 22:30 local
  updates and screenshot processing. Use the existing screenshot folder by
  default; registration does not start an immediate run.
- Encode newly processed screenshots as WebP quality 90 with source ICC, EXIF,
  XMP, transparency, dimensions, and modification time preserved. Report actual
  size savings and retain the original PNG until publication succeeds.

### Behavior or Interface Changes
- Give the schedule installer explicit check, run, dry-run, install-schedule,
  and remove-schedule actions; require an action to avoid accidental installation.
- Advance the filename model to Qwen 3.6 27B after semantic evaluation. Retain
  Moondream 3.1 Photon and the independent ViT-GPT2 MPS captioner.
- Return extension-free filename slugs; the output layer adds the date and
  `.webp`. Preserve existing named PNGs and resolve destination collisions with
  numbered suffixes without overwriting another screenshot.
- Remove project-authored version caps. Upgrade runtime dependencies eagerly
  and require only the minimum Kestrel bridge version needed for current Torch.
- Limit nightly Homebrew upgrades to the project's declared formulas. Log update
  failures and still attempt processing in a fresh interpreter using normal
  caption fallback behavior. Keep Ollama pulls outside the caption installer.
- Add an evaluation-only `--model` option for comparing installed Ollama models.

### Fixes and Maintenance
- Select the fully qualified `mps:0` device and native Photon decoder. Live
  testing exposed a cache-device comparison failure followed by a CUDA-only
  generated-decoder query; both are resolved with supported runtime options.
- Write multiline OCR through ExifTool command arguments instead of its
  line-based input protocol. Check write status and read back OCR and captions.
- Restart the stale Ollama 0.40.4 service onto the installed 0.40.8 release
  before final live filename validation.

### Removals and Deprecations
- Remove unused direct Accelerate and pyvips requirements and the unused vips
  Homebrew formula. Leave shared installed software and unrelated model caches alone.

### Developer Tests and Notes
- Qwen 3.6 passes all six semantic cases on Ollama 0.40.8 in 91 seconds, including
  neutral portraits, conflicting captions, and prompt-injection-themed OCR.
- On the shared first case, Qwen 3.5 produces a comparable filename in 178
  seconds versus 22 seconds for Qwen 3.6. Stop the remaining slow baseline run
  after the next request continues for several minutes; do not claim a complete
  six-case baseline comparison.
- Pass 839 fast tests, including conversion, collision, and original-preservation
  cases. Check real ExifTool roundtrips separately, including multiline Unicode,
  existing EXIF/XMP, color profile, alpha, and modification time.
- Validate Moondream 3.1 Photon Metal and ViT-GPT2 MPS with Torch 2.14.1,
  Torchvision 0.29.1, Moondream SDK 2.6.1, and Kestrel bridge 0.1.2.
- Three disposable screenshot samples shrink to 26.1%, 9.7%, and 8.1% of their
  PNG sizes. Inspect side-by-side renders and open the WebPs in macOS Preview.
- Verify launchd registration, screenshot-folder access, and a dry run under
  the actual LaunchAgent environment. Check update-failure continuation separately.
- Complete a real launchd pipeline run on a disposable screenshot: produce
  `assessment_results_timing.webp` in 30 seconds with a 73.7% size reduction.
  Moondream returns an empty caption on this UI screenshot; the existing quality
  check omits it, and OCR plus ViT-GPT2 successfully drive the filename model.
- The shared Python installation reports unrelated Gradio Client/Hugging Face
  Hub and Torchaudio/Torch dependency conflicts, plus missing Librosa/rembg
  extras. These packages are outside this project's runtime; no unrelated
  packages are changed to resolve them.

### Fixes and Maintenance

- Synchronized shared style guides, tests, and repository support files from the starter template.

## 2026-08-27

### Behavior or Interface Changes
- Add `-S` / `--shuffle` to process screenshots in random order and
  report the active ordering in the plan summary.
- Add `docs/MODELS.md` as the Mac-only authority for model identity, hardware,
  unified-memory, accelerator, cache, and native-runtime requirements.
- Centralize machine-readable model identities and requirements in
  `screenshot_lib/model_catalog.py`; keep SDK adapters independent of model
  selection and remove unused pre-production backend aliases.
- Distinguish the unpinned `moondream` Python SDK version from the Moondream 3.1
  model it loads so Kestrel bridge errors are not mistaken for model selection.
- Make Moondream 3.1 the primary captioner through Photon's native Metal
  runtime on Apple Silicon Macs with at least 24 GB of unified memory.
- Keep ViT-GPT2 as an independent PyTorch MPS captioner. Omit an unavailable or
  invalid backend while continuing with OCR and any remaining visual evidence.
- Remove the pre-production Moondream2 backend and Transformers compatibility
  shim after live validation demonstrated unusable repeated-token output.
- Report Photon validation as ready, memory-skipped, or runtime-unavailable;
  continue model setup with the independent ViT-GPT2 MPS captioner when needed.
- Exercise real captions from Photon and ViT-GPT2 during model installation,
  report detected unified memory, and skip Photon below 24 GB.
- Rename the caption-model setup command to `install_models.py` and update the
  active documentation routes to match its broader responsibility.
- Render model setup with Rich panels, ASCII section rules, and consistent status
  labels for dependencies, Apple acceleration, model loading, cleanup, and success.
- Phrase model-setup output around the actions it performs. Remove the unrelated
  CPU, CUDA, Neural Engine, and Ollama notes from the successful setup path.
- Require Apple MPS for local PyTorch caption inference instead of silently
  falling back to CPU or CUDA.
- After required caption validation, purge explicitly retired Moondream2 and
  Moondream3 Preview repositories while preserving unrelated Hugging Face and
  Ollama models.

### Fixes and Maintenance
- Reject empty and repeated-token captions such as the observed `KeKeKe`
  generation collapse before they reach the filename model.
- Reject compressed mixed-token loops and runaway captions after live MPS
  validation exposed a 2,706-character `Phot`/`Mc`/`PotSup` generation collapse.
- Record that live Photon 2.1.0 validation fails with Torch 2.13 because its
  native MPS bridge currently supports Torch only through 2.12.
- Bound Torch to `>=2.12,<2.13` and its paired Torchvision release to
  `>=0.27,<0.28`. This permits patch upgrades while preventing pip from crossing
  the native Photon bridge's supported minor-version boundary.
- Declare Torchvision as a direct runtime dependency so pip upgrades it with
  Torch instead of retaining an incompatible previously installed wheel.
- Make the Moondream installer upgrade the complete dependency set before model
  preload, preventing stale Torchvision native extensions from breaking
  Transformers imports with a missing `torchvision::nms` operator.
- Filter only the obsolete ViT-GPT2 `masked_bias` checkpoint buffers from its
  load report while preserving all other model compatibility warnings.
- Store all usable captions in image metadata rather than assuming the primary
  Moondream caption exists.
- Keep only durable caption-quality and macOS-requirement pytest coverage;
  classify mocked installer wiring, catalog-shape checks, live model loads,
  dependency imports, and cache-purge proof as one-time implementation checks.

### Decisions and Failures
- Treat Photon's native Metal kernels as the preferred Apple GPU path while
  preserving an independent PyTorch MPS caption path.
- Record that Moondream3 Preview remains unsuitable through Transformers on MPS;
  Moondream 3.1 avoids that limitation through the official Photon runtime.
- Keep `ollama pull qwen3.5:27b` separate from `install_models.py` while
  preserving the intended path back to Apple's system filename models.
- Use the codebase's pre-production state to remove failed legacy caption paths
  instead of maintaining compatibility aliases and shims.

### Developer Tests and Notes
- Confirm all 789 fast tests pass under Python 3.12 after the dependency,
  installer, loader, and documentation changes.
- Confirm pip resolves the bounded pair to Torch 2.12.1 and Torchvision 0.27.1
  on the target Mac. Run real Moondream 3.1 Photon Metal and ViT-GPT2 MPS
  captions successfully with that pair.
- Record that the shared Python installation also contains unrelated Torchaudio
  2.10.0, whose own exact Torch 2.10 dependency remains inconsistent. The
  screenshot application does not import or declare Torchaudio.

## 2026-08-25

### Additions and New Features
- Add a configurable filename-model provider layer backed by Ollama and Apple's
  official `apple-fm-sdk`.
- Default filename generation to the installed `qwen3.5:27b` Ollama model with
  thinking enabled.
- Add focused filename unit tests and a six-case live semantic evaluator for
  model and prompt comparisons.
- Create `screenshot_lib/` for reusable pipeline modules; keep `tools/` for
  standalone commands and remove all imports from `tools/`.

### Behavior or Interface Changes
- Keep Ollama model identity in `DEFAULT_FILENAME_MODEL` as the single
  configuration authority; remove the unused per-call model override path.
- Rewrite the filename LLM instructions around desired actions: interpret OCR
  and captions as evidence, select representative thematic terms, use neutral
  functional language, format a snake_case slug, and return it in XML.
- Rewrite operational agent guidance around the intended configuration and
  verification paths while omitting unwanted alternatives.
- Keep the existing filename-selection rules and Moondream-versus-ViT source
  guidance while changing the result envelope to `<filename>` XML.
- Allow verbose model reasoning outside the XML element. Prefer the parsed XML
  value and retain the previous sanitizer when a response omits usable XML.
- Keep Ollama thinking enabled and remove repository-imposed generation-token
  caps from local filename requests.
- Keep model configuration out of the production CLI; centralize the backend
  and model constants in `screenshot_lib/filename_models.py`.
- Remove the E2E evaluator's `--filename-model` argument. Model identity is
  stable configuration rather than a per-run interaction; the evaluator keeps
  only case selection and the provider mode switch.
- Clarify that custom caption questions apply to Moondream while ViT-GPT2
  remains literal. Caption model selection and MPS compatibility are unchanged.

### Fixes and Maintenance
- Document full Xcode 26+ as a baseline installation requirement for building
  the included official `apple-fm-sdk`; Ollama remains the runtime default.
- Route repo-local Python examples through `source source_me.sh && python` so
  installation, usage, and troubleshooting commands use Python 3.12.
- Declare the Ollama Homebrew formula and Python client dependencies.
- Parse model-supplied XML with a hardened `lxml` parser.
- Keep the caption-module import from shadowing the `screenshot_lib` package in
  the main CLI's filename-model unit-test path.
- Enable the canonical repo-root `PYTHONPATH` extension so standalone commands
  under `tools/` can import `screenshot_lib` after sourcing `source_me.sh`.
- Refresh install, usage, architecture, file-structure, troubleshooting,
  README, and agent-pipeline documentation.

### Removals and Deprecations
- Remove all imports, dependencies, and compatibility paths for the deprecated
  third-party `apple-foundation-models` package.
- Remove the redundant `tools/intelligent_filename.py` wrapper after moving
  runtime ownership to `screenshot_lib/intelligent_filename.py`; use the live
  E2E evaluator for standalone filename-model experiments.
- Remove mock-heavy implementation tests and the unapproved external E2E case
  fixture. Keep durable filename behavior in fast pytest and inline the small
  semantic corpus in the manual E2E evaluator.

### Decisions and Failures
- Keep Ollama as the default because `qwen3.5:27b` has passed the filename
  evaluation corpus on the target Mac; retain the official Apple SDK as an
  selectable provider for continued evaluation.
- Record that `apple-fm-sdk` 0.2.1 installed successfully and reported the
  system model as available, but a minimal generation request failed with SDK
  status 255. A direct Swift probe exposed underlying native
  `ModelManagerServices.ModelManagerError` code 1008, so the observed failure is
  below the prompt, XML, thinking, and token-budget layers.

### Developer Tests and Notes
- Complete a fresh six-pass audit covering scope, tests, style, documentation,
  legacy code, and comments. Confirm 684 fast tests pass in 1.22 seconds and the
  simplified default Qwen dispatcher passes its live unit probe in 33.19 seconds.
- Classify live model and provider probes as one-time implementation checks,
  not permanent pytest cases. The manual E2E evaluator remains outside pytest
  for deliberate model and prompt comparisons.
- Retain four permanent, offline filename behavior tests. Confirm the 684-test
  fast lane passes in 1.21 seconds and the inlined `invoice_source_conflict`
  E2E case passes with `qwen3.5:27b` in 58.06 seconds.
- Confirm the positive filename prompt passes all six semantic cases in 515.05
  seconds, with individual cases taking 43.14 to 126.30 seconds. Preserve the
  semantic result and record the slower single-run latency for future comparison
  rather than attributing it to prompt wording without repeated measurements.
- Keep Apple MPS on Moondream2 because Moondream3 Preview still requires
  unsupported FlexAttention operations.
- Confirm `qwen3.5:27b` passed all six live filename evaluation cases in
  315.67 seconds; individual cases took 16.95 to 100.96 seconds.

## 2026-06-16

### Behavior or Interface Changes
- Skip screenshots whose smaller dimension is under 16 px, since they are accidental click-drag captures with no usable content.
- Hard delete captures whose smaller dimension is under 4 px (respecting `--dry-run`), as they are pure garbage.

### Fixes and Maintenance
- Fix a crash where a 2x1 px screenshot reached the ViT-GPT2 backend and raised `ValueError: mean must have 1 elements if it is an iterable, got 3`; the size guard now stops degenerate images before any vision model runs.
- Add the missing type annotations flagged by `tests/test_function_typing.py` across `screenshot-renamer.py`, `tests/conftest.py`, and the `tools/` modules; replace `typing` imports with builtin generics and PEP 604 unions.
- Refresh `docs/CODE_ARCHITECTURE.md` and `docs/FILE_STRUCTURE.md` to match the current test layout, dropping the removed `tests/test_import_requirements.py` reference and the hardcoded interpreter path.

## 2026-05-26
- Add `docs/CODE_ARCHITECTURE.md` and refresh `docs/FILE_STRUCTURE.md` from the current repo layout.
- Remove dependency and model revision pins so installs track current upstream packages and models.
- Add `install_moondream.py` to install dependencies and preload the latest Moondream model.
- Remove the non-pip `exiftool` entry from `pip_requirements.txt`.
- Remove stale `einops` runtime dependency after switching to the latest Moondream model.
- Stop loading a separate Moondream tokenizer during setup because Moondream 3 handles tokenization inside the model.
- Clarify in the Moondream installer that Hugging Face is used for model downloads while caption inference runs locally.
- Select Moondream2 automatically on Apple MPS because Moondream3 Preview's FlexAttention path does not support MPS tensors.
- Load Moondream2 on CPU before moving it to MPS to avoid a Transformers 5 device-map warmup error.
- Add a small Transformers 5 compatibility shim for Moondream2's tied-weight metadata.
- Restore a `transformers<5` compatibility cap because the current Transformers 5 path is broken for Moondream on Apple MPS.
- Reject Apple Foundation Models error text before it can become a screenshot filename.
- Document the Moondream setup step in README, install, and usage docs.

## 2026-01-02
- Add ANSI color output with `--no-color` support for clearer CLI status cues.
- Silence noisy ViT-GPT2 attention mask warnings during caption generation.
- Color ETA lines distinctly from other runtime output.
- Format ETA clock as AM/PM without seconds.
- Skip screenshots that disappear mid-run instead of crashing.
- Print rename actions using basenames with a wrapped `->` line for readability.

## 2025-12-20
- Refresh README structure and shorten the main overview.
- Add install, usage, and troubleshooting docs.
- Update repo documentation guidance and add an authors cleanup.
- Align dependency docs and filenames with `pip_requirements.txt`.
- Add a file structure reference.
- Keep `Brewfile` for standard `brew bundle` discovery and update docs.
