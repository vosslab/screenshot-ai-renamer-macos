#!/usr/bin/env python3
"""Print both local model captions and OCR for one image as JSON."""

import sys

import screenshot_lib.image_captions


if __name__ == '__main__':
	sys.exit(screenshot_lib.image_captions.main())
