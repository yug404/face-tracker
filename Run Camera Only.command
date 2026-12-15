#!/bin/zsh
cd -- "${0:A:h}" || exit 1
./.venv/bin/python Thrust/main.py --camera-only
result=$?
if (( result != 0 )) && [[ -t 0 ]]; then
  read "?Press Return to close."
fi
exit $result
