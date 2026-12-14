"""Print Moondream and ViT-GPT2 captions and OCR for one image as JSON."""

import os
import sys
import json
import argparse
import contextlib
from pathlib import Path
from collections.abc import Iterator


BACKENDS = ('moondream', 'vit-gpt2')


#============================================
@contextlib.contextmanager
def open_captioners(prompt: str | None = None, backends: tuple[str, ...] = BACKENDS) -> Iterator[tuple[dict, dict]]:
	"""Load selected local models once and retain any setup errors by backend."""
	import screenshot_lib.generate_caption

	unknown = set(backends) - set(BACKENDS)
	if unknown:
		raise ValueError(f'Unknown caption backends: {", ".join(sorted(unknown))}')
	if len(backends) != len(set(backends)):
		raise ValueError('Caption backends must be unique.')

	models = {}
	errors = {}
	try:
		with contextlib.redirect_stdout(sys.stderr):
			for backend in backends:
				try:
					models[backend] = screenshot_lib.generate_caption.setup_ai_components(prompt, backend)
				except (ImportError, OSError, RuntimeError, ValueError) as error:
					errors[backend] = str(error)
		yield models, errors
	finally:
		with contextlib.redirect_stdout(sys.stderr):
			for model in models.values():
				screenshot_lib.generate_caption.close_ai_components(model)


#============================================
def describe_image(path: Path, captioners: tuple[dict, dict], previous: dict | None = None) -> dict:
	"""Record each caption and OCR separately, retrying any missing results."""
	import screenshot_lib.extract_text
	import screenshot_lib.generate_caption

	models, setup_errors = captioners
	previous = previous or {}
	previous_captions = previous.get('captions', {})
	captions = previous_captions.copy()
	for backend in BACKENDS:
		if backend not in models and backend not in setup_errors:
			continue
		prior_caption = previous_captions.get(backend, {})
		if 'text' in prior_caption:
			captions[backend] = prior_caption
			continue
		if backend in setup_errors:
			captions[backend] = {'error': setup_errors[backend]}
			continue
		model = models[backend]
		entry = {'model': model['model_id'], 'runtime': model['backend']}
		try:
			with contextlib.redirect_stdout(sys.stderr):
				entry['text'] = screenshot_lib.generate_caption.generate_caption(str(path), model)
		except (OSError, RuntimeError, ValueError) as error:
			entry['error'] = str(error)
		captions[backend] = entry

	result = {'captions': captions}
	try:
		if 'ocr' in previous:
			result['ocr'] = previous['ocr']
		else:
			result['ocr'] = screenshot_lib.extract_text.extract_text_from_image(str(path))
	except (OSError, RuntimeError, ValueError) as error:
		result['ocr_error'] = str(error)
	return result


#============================================
def main() -> int:
	"""Write a single JSON object to stdout."""
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('image', type=Path, help='Path to a raster image')
	parser.add_argument('--prompt', help='Custom question for Moondream')
	args = parser.parse_args()
	if not args.image.is_file():
		parser.error(f'Image file does not exist: {args.image}')

	os.environ['HF_HUB_OFFLINE'] = '1'
	with open_captioners(args.prompt) as captioners:
		result = describe_image(args.image, captioners)
	result['path'] = str(args.image)
	print(json.dumps(result, ensure_ascii=False, indent=2))
	return int(any('error' in result['captions'][backend] for backend in BACKENDS))


if __name__ == '__main__':
	sys.exit(main())
