
# Watch gwf status with colors, stop with Ctrl+C
#   -f FILE: workflow file, as in gwf -f (optional, default: workflow.py)
#   -n SECONDS: refresh interval (optional, default: $INTERVAL or 5)
#   summary / grouped: how to show the status (gwf status -f ...)
#   anything else (target names, -s completed, ...) is passed to gwf status
# Examples:
#   gwfwatch
#   gwfwatch -f workflow_other.py summary
#   gwfwatch -n 10 single_target_name
gwfwatch() {
    local interval=${INTERVAL:-5}
    local wfile=""
    local args=()
    while [ "$#" -gt 0 ]; do
        case "$1" in
            -f) wfile=$2; shift 2 ;;
            -n) interval=$2; shift 2 ;;
            # shortcut: a target called summary/grouped/default cannot be watched by name
            summary|grouped|default) args+=(-f "$1"); shift ;;
            *)  args+=("$1"); shift ;;
        esac
    done
    if [ -n "$wfile" ] && [ ! -f "$wfile" ]; then
        echo "gwfwatch: workflow file '$wfile' not found" >&2
        return 1
    fi

    local cmd="gwf"
    [ -n "$wfile" ] && cmd+=" -f $(printf '%q' "$wfile")"
    # quote the arguments so they survive being passed through watch and script
    cmd+=" status"
    [ "${#args[@]}" -gt 0 ] && cmd+="$(printf ' %q' "${args[@]}")"
    # script gives gwf a fake terminal so it keeps colors, watch -c renders them.
    # </dev/null: without it script grabs the keyboard in raw mode and Ctrl+C never stops watch.
    watch -c -n "$interval" "script -qc $(printf '%q' "$cmd") /dev/null </dev/null"
}
