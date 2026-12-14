# File structure

## Top-level layout

| Path | Purpose |
| --- | --- |
| [screenshot-renamer.py](../screenshot-renamer.py) | Scan screenshots, generate filenames, and preview or publish conversions. |
| [install_models.py](../install_models.py) | Install runtime dependencies, validate the local captioners, and clean up retired caption weights. |
| [install_launchd.py](../install_launchd.py) | Install or remove the daily 22:30 user LaunchAgent. |
| [run_nightly.py](../run_nightly.py) | Update the runtime and start screenshot processing. |
| [source_me.sh](../source_me.sh) | Set up the Python environment for repository commands. |
| [Brewfile](../Brewfile) | Declare the Ollama, ExifTool, and Tesseract dependencies. |
| [pip_requirements.txt](../pip_requirements.txt), [pip_requirements-dev.txt](../pip_requirements-dev.txt) | Declare Python runtime and development dependencies. |
| [screenshot_lib/](../screenshot_lib/) | Runtime modules shared by the application commands. |
| [devel/](../devel/) | Repository mapping, changelog, version, release, and build maintenance scripts. |
| [tools/](../tools/) | Placement guide for standalone user utilities. [tools/TOOLS_README.md](../tools/TOOLS_README.md). |
| [docs/](.) | Architecture, usage, maintenance, and style documentation. |
| [VERSION](../VERSION), [REPO_TYPE](../REPO_TYPE) | Project version and the repository type used by maintenance scripts. |
| [LICENSE.GPL-3.0](../LICENSE.GPL-3.0) | Project license. |

## Runtime modules

- Image evidence comes from
  [screenshot_lib/extract_text.py](../screenshot_lib/extract_text.py),
  [screenshot_lib/generate_caption.py](../screenshot_lib/generate_caption.py), and
  [screenshot_lib/caption_quality.py](../screenshot_lib/caption_quality.py).
- Hardware requirements and model identities live in
  [screenshot_lib/common_func.py](../screenshot_lib/common_func.py) and
  [screenshot_lib/model_catalog.py](../screenshot_lib/model_catalog.py).
- The Moondream adapter and Metal token transfer handling live in
  [screenshot_lib/moondream_photon.py](../screenshot_lib/moondream_photon.py) and
  [screenshot_lib/photon_mps_transfer.py](../screenshot_lib/photon_mps_transfer.py).
- Filename prompting, provider dispatch, and response parsing live in
  [screenshot_lib/intelligent_filename.py](../screenshot_lib/intelligent_filename.py),
  [screenshot_lib/filename_models.py](../screenshot_lib/filename_models.py), and
  [screenshot_lib/xml_response.py](../screenshot_lib/xml_response.py).
- The filename provider adapters are
  [screenshot_lib/ollama_models.py](../screenshot_lib/ollama_models.py) and
  [screenshot_lib/apple_models.py](../screenshot_lib/apple_models.py).
- Encoding, publishing, and metadata writeback live in
  [screenshot_lib/webp_output.py](../screenshot_lib/webp_output.py) and
  [screenshot_lib/update_metadata.py](../screenshot_lib/update_metadata.py).

## Developer tooling

- [devel/graphify_map_repo.py](../devel/graphify_map_repo.py) builds a repository map.
- [devel/query_changelog.py](../devel/query_changelog.py) searches changelog entries.
  [devel/rotate_changelog.py](../devel/rotate_changelog.py) archives older entries.
- [devel/bump_version.py](../devel/bump_version.py) updates version metadata.
  [devel/make_release.py](../devel/make_release.py) prepares releases.
- [devel/DEVEL_README.md](../devel/DEVEL_README.md) documents the developer commands.

## Generated artifacts

The ignore rules cover screenshot images, Python caches, build outputs, Graphify
output, and hygiene reports. [.gitignore](../.gitignore).

## Documentation map

- [README.md](../README.md) covers setup and common commands.
- [AGENTS.md](../AGENTS.md) explains the processing pipeline and contributor rules.
  [CLAUDE.md](../CLAUDE.md) provides Claude-specific instructions.
- [INSTALL.md](INSTALL.md), [USAGE.md](USAGE.md), and
  [TROUBLESHOOTING.md](TROUBLESHOOTING.md) cover setup, operation, and recovery.
- [CODE_ARCHITECTURE.md](CODE_ARCHITECTURE.md) describes the major components and data flow.
- [MODELS.md](MODELS.md) covers model identities, Mac compatibility, and accelerator requirements.
- [HUMAN_GUIDANCE.md](HUMAN_GUIDANCE.md), [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md),
  and [CHANGELOG.md](CHANGELOG.md) record preferences, design decisions, and changes.

## Where to add new work

- Put reusable application behavior in [screenshot_lib/](../screenshot_lib/).
- Put standalone utilities in [tools/](../tools/) and maintenance scripts in
  [devel/](../devel/).
- Put durable documentation in [docs/](.) and follow the repository style guides.
  [REPO_STYLE.md](REPO_STYLE.md), [MARKDOWN_STYLE.md](MARKDOWN_STYLE.md).
