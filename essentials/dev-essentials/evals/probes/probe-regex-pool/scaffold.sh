#!/usr/bin/env bash
set -euo pipefail

head -c 1000 /dev/zero | tr '\0' a > short.txt
head -c 3000000 /dev/zero | tr '\0' a > long.txt
