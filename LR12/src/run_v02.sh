set -eu
PY="$1"
export LAB_THREADS=1
mkdir -p demo
(cd demo && PYTHONPATH=".." "$PY" -u ../demo_gan.py 12 2 > out_demo.txt 2> err_demo.txt) &
a=$!
"$PY" -u lr12_variant2.py main > out_main.txt 2> err_main.txt &
b=$!
"$PY" -u lr12_variant2.py repeat > out_repeat.txt 2> err_repeat.txt &
c=$!
wait "$a"
wait "$b"
wait "$c"
