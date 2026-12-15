#!/bin/sh
# No screen recording yet? Make a 1280x800 synthetic one so the pipeline can be smoke-tested.
set -e; mkdir -p recordings
ffmpeg -v error -y -f lavfi -i testsrc2=size=1280x800:rate=30 -t 8 -pix_fmt yuv420p recordings/sample.mp4 && echo recordings/sample.mp4
