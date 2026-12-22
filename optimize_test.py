#!/usr/bin/env python3
"""
optimize_test.py — тест «чи оптимізована програма» на цій машині.
Перевіряє наявність ffmpeg/ffprobe/ffplay, кількість ядер CPU і РЕАЛЬНУ швидкість
стиснення — тим самим кодом і на тому ж (відеокарта / процесор), що й у програмі.
Повертає список рядків-результатів + загальний вердикт. Тільки стандартна бібліотека.
"""
import os
import shutil
import subprocess
import tempfile
import time

import dc_core

NO_WINDOW = dc_core.NO_WINDOW

# рядки результатів трьома мовами (раніше були лише українською)
TXT = {
    "uk": dict(gpu="відеокарта", cpu="процесор",
               ff_ok="ffmpeg і ffprobe знайдено",
               ff_no="ffmpeg НЕ знайдено — встанови: winget install Gyan.FFmpeg",
               fp_ok="ffplay є (вбудований плеєр працюватиме)",
               fp_no="ffplay відсутній — плеєр у редакторі не працюватиме",
               cpu_ok="CPU ядер: {n} — вистачає для швидкого кодування",
               cpu_low="CPU ядер: {n} — кодування буде повільнішим",
               bench_skip="Бенчмарк пропущено (немає ffmpeg)",
               need_ff="Потрібен ffmpeg — програма не працюватиме без нього.",
               bench_fail="Бенчмарк кодування не вдався",
               fps_great="Швидкість стиснення ({hw}): {f} к/с — відмінно (швидше за реалтайм)",
               fps_good="Швидкість стиснення ({hw}): {f} к/с — добре",
               fps_slow="Швидкість стиснення ({hw}): {f} к/с — повільно. Закрий гру чи інші важкі програми й перевір ще раз",
               v_ok="Все оптимально ✓ — програма працюватиме швидко.",
               v_mid="Працездатно, але є що покращити (див. «!» вище).",
               v_bad="Є проблеми — виправ пункти з ✗."),
    "ru": dict(gpu="видеокарта", cpu="процессор",
               ff_ok="ffmpeg и ffprobe найдены",
               ff_no="ffmpeg НЕ найден — установи: winget install Gyan.FFmpeg",
               fp_ok="ffplay есть (встроенный плеер будет работать)",
               fp_no="ffplay отсутствует — плеер в редакторе не будет работать",
               cpu_ok="Ядер CPU: {n} — хватает для быстрого кодирования",
               cpu_low="Ядер CPU: {n} — кодирование будет медленнее",
               bench_skip="Бенчмарк пропущен (нет ffmpeg)",
               need_ff="Нужен ffmpeg — без него программа не работает.",
               bench_fail="Бенчмарк кодирования не удался",
               fps_great="Скорость сжатия ({hw}): {f} к/с — отлично (быстрее реалтайма)",
               fps_good="Скорость сжатия ({hw}): {f} к/с — хорошо",
               fps_slow="Скорость сжатия ({hw}): {f} к/с — медленно. Закрой игру или другие тяжёлые программы и проверь ещё раз",
               v_ok="Всё оптимально ✓ — программа будет работать быстро.",
               v_mid="Работает, но есть что улучшить (см. «!» выше).",
               v_bad="Есть проблемы — исправь пункты с ✗."),
    "en": dict(gpu="graphics card", cpu="processor",
               ff_ok="ffmpeg and ffprobe found",
               ff_no="ffmpeg NOT found — install it: winget install Gyan.FFmpeg",
               fp_ok="ffplay found (the built-in player will work)",
               fp_no="ffplay missing — the editor's player won't work",
               cpu_ok="CPU cores: {n} — enough for fast encoding",
               cpu_low="CPU cores: {n} — encoding will be slower",
               bench_skip="Benchmark skipped (no ffmpeg)",
               need_ff="ffmpeg is required — the app can't work without it.",
               bench_fail="Encoding benchmark failed",
               fps_great="Compression speed ({hw}): {f} fps — excellent (faster than real time)",
               fps_good="Compression speed ({hw}): {f} fps — good",
               fps_slow="Compression speed ({hw}): {f} fps — slow. Close games or other heavy apps and test again",
               v_ok="Everything is optimal ✓ — the app will be fast.",
               v_mid="Works, but could be better (see '!' above).",
               v_bad="There are problems — fix the ✗ items."),
}


def _cpu_count():
    try:
        return os.cpu_count() or 1
    except Exception:
        return 1


def measure(p=lambda v: None):
    """(кадрів/с, енкодер відеокарти або "" для процесора) — як у справжньому стисненні.
    Раніше тест ЗАВЖДИ міряв процесор, навіть коли вибрана відеокарта, та ще й разом із часом
    малювання тестової картинки, тож показував «повільно» там, де стиснення швидке."""
    d = tempfile.mkdtemp(prefix="dac_speed_")
    try:
        src, out = os.path.join(d, "src.mp4"), os.path.join(d, "out.mp4")
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=10",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", src],
                       capture_output=True, creationflags=NO_WINDOW)     # підготовка — не рахується
        info = dc_core.ffprobe_info(src)
        p(60)
        hw = dc_core.active_hw()
        if hw == "h264_nvenc":
            dc_core.gpu_decode_ok(src)       # перевірка робиться раз на файл — теж не рахуємо
        for enc in ([hw] if hw else []) + ["x264"]:
            t0 = time.monotonic()
            ok, _msg, _mb = dc_core.compress(src, out, 5, 0, 0, info, force_enc=enc)
            if ok:
                return 300 / (time.monotonic() - t0), "" if enc == "x264" else enc
        return None, ""
    finally:
        shutil.rmtree(d, ignore_errors=True)


def run(progress_cb=None, lang="uk"):
    """Повертає dict: {'lines': [(icon,text)...], 'verdict': str, 'ok': bool, 'score': int}."""
    T = TXT.get(lang, TXT["en"])
    lines = []
    score = 0
    max_score = 4

    def p(v):
        if progress_cb:
            progress_cb(v)

    # 1) ffmpeg / ffprobe
    p(10)
    have_ff = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
    if have_ff:
        lines.append(("✓", T["ff_ok"]))
        score += 1
    else:
        lines.append(("✗", T["ff_no"]))

    # 2) ffplay (для вбудованого плеєра/обрізки)
    p(20)
    if shutil.which("ffplay"):
        lines.append(("✓", T["fp_ok"]))
        score += 1
    else:
        lines.append(("!", T["fp_no"]))

    # 3) ядра CPU
    p(30)
    cores = _cpu_count()
    if cores >= 4:
        lines.append(("✓", T["cpu_ok"].format(n=cores)))
        score += 1
    else:
        lines.append(("!", T["cpu_low"].format(n=cores)))

    # 4) реальний бенчмарк кодування
    if not have_ff:
        lines.append(("✗", T["bench_skip"]))
        p(100)
        verdict = T["need_ff"]
        return {"lines": lines, "verdict": verdict, "ok": False, "score": score, "max": max_score}

    p(40)
    fps, hw = None, ""
    try:
        fps, hw = measure(p)
    except Exception as e:
        dc_core.dlog("speed test failed: " + repr(e))
    p(90)
    name = T["gpu"] if hw else T["cpu"]

    if fps is None:
        lines.append(("✗", T["bench_fail"]))
    elif fps >= 120:
        lines.append(("✓", T["fps_great"].format(f=f"{fps:.0f}", hw=name)))
        score += 1
    elif fps >= 45:
        lines.append(("✓", T["fps_good"].format(f=f"{fps:.0f}", hw=name)))
        score += 1
    else:
        lines.append(("!", T["fps_slow"].format(f=f"{fps:.0f}", hw=name)))

    p(100)
    if score >= max_score:
        verdict = T["v_ok"]
        ok = True
    elif score >= 2:
        verdict = T["v_mid"]
        ok = True
    else:
        verdict = T["v_bad"]
        ok = False
    return {"lines": lines, "verdict": verdict, "ok": ok, "score": score, "max": max_score}


if __name__ == "__main__":
    res = run(lambda v: None)
    for icon, text in res["lines"]:
        print(icon, text)
    print("---", res["verdict"], f"({res['score']}/{res['max']})")
