# ЛР №12, вариант 2. Скрипт Engee.
# %% Среда и фоновый запуск
using Dates, SHA
W = "/user/LR12-14/LR12"
PY = "/user/.user_venvs/py3.11/bin/python3"
println("UTC: ", now(UTC), "; Julia ", VERSION)
for f in ("journal.md", "lr12_variant2.py")
    println(f, " SHA-256 ", bytes2hex(open(sha256, joinpath(W, f))))
end
cmd = "cd '$W' && setsid nohup flock -n .run.lock sh run_v02.sh '$PY' > out_v02.txt 2> err_v02.txt < /dev/null &"
run(`sh -c $cmd`)
println("Фоновый запуск: ", now(UTC), " UTC")

# %% Ход расчёта
W = "/user/LR12-14/LR12"
for f in ("out_main.txt", "out_repeat.txt", "demo/out_demo.txt", "err_main.txt")
    p = joinpath(W, f)
    isfile(p) && println(f, ": ", join(last(readlines(p), 3), "\n"))
end

# %% Просмотр сохранённых результатов
using Dates
cd("/user/LR12-14/LR12")
println("Просмотр сохранённых результатов: ", now(UTC), " UTC; Julia ", VERSION)
for f in ("out_main.txt", "out_repeat.txt", "demo/out_demo.txt", "out_v02.txt")
    isfile(f) && println("\n== ", f, "\n", read(f, String))
end
