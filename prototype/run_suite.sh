# Whole test suite, one process per test file, four at a time. Usage: bash prototype/run_suite.sh FOLDER   (. or archive/original)
cd "$1"; T=$(mktemp -d)
# The slowest files start first, so that no long one is left running alone at the end.
SLOW="test_sim_ai_brain test_sim_ai_chances test_demo_match test_sim_match_harness test_sim_motion test_sim_variation"
FILES=$(for f in $SLOW $(ls test_*.py | sed 's/\.py$//'); do [ -f "$f.py" ] && echo "$f"; done | awk '!seen[$0]++')
echo "$FILES" | xargs -P 4 -I{} sh -c "python -m unittest {} > '$T/{}' 2>&1"
grep "^ERROR\|^FAIL" "$T"/* | sed "s|$T/||"
echo "total: $(grep -h '^Ran' "$T"/* | awk '{s+=$2} END {print s}') tests, files OK: $(grep -lx 'OK' "$T"/* | wc -l) of $(echo "$FILES" | wc -l)"
grep -h -A25 "^ERROR\|^FAIL:" "$T"/* | cut -c1-220 | head -${2:-60}
