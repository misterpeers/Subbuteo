# Whole test suite in parallel parts. Usage: bash prototype/run_suite.sh FOLDER   (. or archive/original)
cd "$1"; T=$(mktemp -d)
run() { n=$1; shift; python -m unittest "$@" > "$T/$n" 2>&1; }
A="test_sim_match test_demo_match"; B="test_sim_ai_brain test_sim_turns"; C="test_sim_variation test_sim_match_harness test_sim_replay test_sim_goalkeeper"
D=$(ls test_*.py | sed 's/\.py$//' | grep -vxF "$(echo $A $B $C | tr ' ' '\n')")
run a $A & run b $B & run c $C & run d $D & wait
grep -h "^ERROR\|^FAIL\|^Ran" "$T"/*; echo "total: $(grep -h '^Ran' "$T"/* | awk '{s+=$2} END {print s}') tests, parts OK: $(grep -lx 'OK' "$T"/* | wc -l) of 4"
grep -h -A25 "^ERROR\|^FAIL:" "$T"/* | cut -c1-220 | head -${2:-60}
