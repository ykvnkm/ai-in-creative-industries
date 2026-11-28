# ЛР №15–16, вариант 2. Скрипт Engee.
# %% Среда и запуск
using Dates, SHA
W = "/user/LR15-16"
PY = "/user/.user_venvs/py3.11/bin/python3"
println("Дата и время UTC: ", now(UTC), "; Julia ", VERSION)
for file in ("spec.md", "prompts.json", "lr1516_variant2.py", "lab1516_lib.py", "lab14_lib.py", "lab09_llm.py")
    println(file, " SHA-256 ", bytes2hex(open(sha256, joinpath(W, file))))
end
error_log = joinpath(W, "err_v02.txt")
if isfile(error_log) && occursin("No module named 'torchvision'", read(error_log, String))
    cp(error_log, joinpath(W, "err_setup.txt"); force=true)
end
wrapper = """
set -eu
cd '$W'
'$PY' -m pip install --disable-pip-version-check 'diffusers==0.32.2' 'transformers==4.57.6' > pip.log 2>&1
if ! '$PY' -c 'import torch, torchvision' >> pip.log 2>&1; then
    '$PY' -m pip install --disable-pip-version-check --no-deps --index-url https://download.pytorch.org/whl/cpu 'torchvision==0.19.1+cpu' >> pip.log 2>&1
fi
'$PY' -u lr1516_variant2.py run
'$PY' -u lr1516_variant2.py repeat
"""
write(joinpath(W, "run_v02.sh"), wrapper)
run(`sh -c "cd '$W' && setsid nohup flock -n .run.lock sh run_v02.sh > out_v02.txt 2> err_v02.txt < /dev/null &"`)
println("Фоновый запуск: ", now(UTC), " UTC")

# %% Ход расчёта
for name in ("out_v02.txt", "err_v02.txt", "pip.log")
    path = joinpath(W, name)
    println(name)
    isfile(path) && println(join(last(readlines(path), 10), "\n"))
end

# %% Только лист для слепой оценки
using Images
load(joinpath(W, "v02", "blind_sheet.png"))
