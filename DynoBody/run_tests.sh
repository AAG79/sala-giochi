#!/bin/bash
# DynoBody — test runner
cd "$(dirname "$0")"
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 -m unittest discover -s tests -v
