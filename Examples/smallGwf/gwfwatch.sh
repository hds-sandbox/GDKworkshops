
# Watch gwf status with colors
#   -w: workflow file (optional, default:workflow.py)
#   -n: refresh interval in seconds (optional, default:$INTERVAL or 5)
#   other arguments are passed to gwf status (put them after -w and -n)
# Examples:
#   gwfwatch
#   gwfwatch -w workflow_other.py -f summary
#   gwfwatch -n 10 single_target_name
gwfwatch() {
    local interval=${INTERVAL:-5}
    local wfile=""
    while [ "$#" -gt 0 ]; do
        case "$1" in
            -w) wfile=$2; shift 2 ;;
            -n) interval=$2; shift 2 ;;
            *)  break ;;
        esac
    done

    local cmd="gwf"
    [ -n "$wfile" ] && cmd+=" -f $(printf '%q' "$wfile")"
    # quote the arguments so they survive being passed through watch and script
    cmd+=" status"
    [ "$#" -gt 0 ] && cmd+="$(printf ' %q' "$@")"
    # script gives gwf a fake terminal so it keeps colors, watch -c renders them
    watch -c -n "$interval" "script -qc $(printf '%q' "$cmd") /dev/null"
}
