#!/usr/bin/env bash
# Source this file in Bash. Leave non-eval commands to the installed CLI.
_vasar_codex_eval_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P) || return 2
codex() {
    if [[ ${1-} == plugin && ${2-} == eval ]]; then
        shift 2
        python3 -I -B "$_vasar_codex_eval_root/codex_eval.py" "$@"
    else
        command codex "$@"
    fi
}
