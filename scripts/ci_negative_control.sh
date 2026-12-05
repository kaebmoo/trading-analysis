#!/usr/bin/env bash
set -euo pipefail

test_file=tests/unit/test_zz_negative_control.py
if [[ -e "$test_file" || -L "$test_file" ]]; then
    printf 'negative control: %s already exists\n' "$test_file" >&2
    exit 1
fi

set -o noclobber
exec 3> "$test_file"
trap 'rm -f -- "$test_file"' EXIT
trap 'exit 1' HUP INT TERM
cat >&3 <<'PY'
def test_injected_failure() -> None:
    assert len(()) == 1
PY
exec 3>&-

if make check; then
    printf 'negative control: injected failure was missed\n' >&2
    exit 1
fi
printf 'negative control: injected failure detected\n'

rm -- "$test_file"
trap - EXIT
make check
printf 'negative control: clean run passed\n'
