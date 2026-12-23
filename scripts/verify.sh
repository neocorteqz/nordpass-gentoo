#!/bin/bash
# Do not print process arguments, which can contain login callbacks.
xdg-mime query default x-scheme-handler/nordpass
busctl --user status org.freedesktop.secrets 2>/dev/null | grep -E '^(Comm|PID|Exe)=' || echo "Check Secret Service manually."
count=0
for p in /proc/[0-9]*; do
    [[ $(readlink "$p/exe" 2>/dev/null) == /opt/nordpass/nordpass ]] || continue
    status=$(grep -E '^(NSpid|NoNewPrivs|Seccomp|Seccomp_filters):' "$p/status" 2>/dev/null) || continue
    ((count+=1))
    echo "Process ${p##*/}"
    printf '%s\n' "$status"
    if grep -azqx -- '--type=renderer' "$p/cmdline" 2>/dev/null; then
        echo 'Renderer argument visible'
    else
        echo 'Role unknown'
    fi
    if grep -azEq '^--(no-sandbox|disable-seccomp-filter-sandbox|disable-namespace-sandbox)$' "$p/cmdline" 2>/dev/null; then
        echo 'Warning: sandbox disabling flag visible'
    fi
done
if (( !count )); then echo 'No packaged process visible'; exit 1; fi
