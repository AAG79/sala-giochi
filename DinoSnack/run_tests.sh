#!/bin/bash
# DinoSnack — test runner

cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
