import os
import shutil
import subprocess
import tempfile
import unittest

import dc_core
import media

HAVE_FF = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def _ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
                   check=True, creationflags=dc_core.NO_WINDOW)


def _probe(path, entries):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                           "-show_entries", entries, "-of", "csv=p=0", path],
                          capture_output=True, text=True,
                          creationflags=dc_core.NO_WINDOW).stdout.strip()


class ScaleTests(unittest.TestCase):
    def test_portrait_uses_short_side(self):
        # вертикальне 1080x1920 при достатньому бітрейті не зменшується
        info = {"duration": 10, "width": 1080, "height": 1920, "has_audio": True}
        self.assertEqual(dc_core.pick_auto_scale(info, 20, 128), 0)

    def test_never_upscales_small_video(self):
        info = {"duration": 3000, "width": 320, "height": 240, "has_audio": True}
        self.assertEqual(dc_core.pick_auto_scale(info, 20, 128), 0)

    def test_long_video_is_downscaled(self):
        info = {"duration": 600, "width": 1920, "height": 1080, "has_audio": True}
        self.assertIn(dc_core.pick_auto_scale(info, 20, 128), (480, 360, 240))


class MessageTests(unittest.TestCase):
    def tearDown(self):
        dc_core.LANG = "en"

    def test_messages_follow_language(self):
        dc_core.LANG = "en"
        self.assertEqual(dc_core.cancelled_msg(), "Cancelled.")
        dc_core.LANG = "uk"
        self.assertEqual(dc_core.cancelled_msg(), "Скасовано.")

    def test_low_bitrate_message_is_localized(self):
        dc_core.LANG = "en"
        info = {"duration": 100000, "width": 640, "height": 360, "has_audio": False, "fps": 30}
        ok, msg, _ = dc_core.compress("x.mp4", "y.mp4", 1, 0, 0, info)
        self.assertFalse(ok)
        self.assertIn("Bitrate", msg)


class OutputDirTests(unittest.TestCase):
    def test_writable_dir_keeps_original_folder(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "clip.mp4")
            self.assertEqual(dc_core.output_name(p, 20), os.path.join(d, "clip_discord_20mb.mp4"))

    def test_missing_dir_falls_back_to_temp(self):
        p = os.path.join(tempfile.gettempdir(), "no_such_dir_dac_test", "clip.mp4")
        out = dc_core.output_name(p, 20)
        self.assertTrue(out.startswith(dc_core.FALLBACK_DIR))
        self.assertTrue(out.endswith("clip_discord_20mb.mp4"))


@unittest.skipUnless(HAVE_FF, "ffmpeg missing")
class EncodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dac_test_")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_yuv444_source_becomes_playable_yuv420p(self):
        src = os.path.join(self.tmp, "src444.mp4")
        _ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=4", "-f", "lavfi", "-i", "sine=d=4",
            "-pix_fmt", "yuv444p", "-c:v", "libx264", "-c:a", "aac", "-shortest", src)
        info = dc_core.ffprobe_info(src)
        out = os.path.join(self.tmp, "out.mp4")
        ok, msg, mb = dc_core.compress(src, out, 1, 0, 64, info)
        self.assertTrue(ok, msg)
        self.assertLessEqual(mb, dc_core.target_ceiling(1))
        self.assertEqual(_probe(out, "stream=pix_fmt"), "yuv420p")

    def test_portrait_trim_keeps_orientation(self):
        src = os.path.join(self.tmp, "portrait.mp4")
        _ff("-f", "lavfi", "-i", "testsrc2=s=360x640:r=30:d=4", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", src)
        info = dc_core.ffprobe_info(src)
        out = os.path.join(self.tmp, "portrait_out.mp4")
        ok, msg, _ = dc_core.compress(src, out, 1, 240, 0, info, start=1.0, dur=2.0)
        self.assertTrue(ok, msg)
        w, h = (int(v) for v in _probe(out, "stream=width,height").split(","))
        self.assertEqual(w, 240)
        self.assertGreater(h, w)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", out], capture_output=True, text=True,
                                   creationflags=dc_core.NO_WINDOW).stdout)
        self.assertAlmostEqual(dur, 2.0, delta=0.15)

    def test_split_produces_parts_under_limit(self):
        src = os.path.join(self.tmp, "long.mp4")
        _ff("-f", "lavfi", "-i", "testsrc2=s=320x240:r=15:d=6", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", src)
        info = dc_core.ffprobe_info(src)
        ok, msg, outs = dc_core.split_compress(src, 1, False, 0, info, n_parts=2)
        self.assertTrue(ok, msg)
        self.assertEqual(len(outs), 2)
        for p in outs:
            self.assertLessEqual(os.path.getsize(p) / 1048576, dc_core.target_ceiling(1))

    def test_animated_gif_stays_animated_and_loops(self):
        src = os.path.join(self.tmp, "anim.gif")
        _ff("-f", "lavfi", "-i", "testsrc2=s=200x200:r=10:d=2", src)
        out = os.path.join(self.tmp, "anim.webp")
        ok, msg, mb = media.compress_image(src, out, 1)
        self.assertTrue(ok, msg)
        with open(out, "rb") as f:
            data = f.read()
        self.assertIn(b"ANIM", data)          # анімований WebP
        anim = data.index(b"ANIM")
        loops = int.from_bytes(data[anim + 12:anim + 14], "little")
        self.assertEqual(loops, 0)            # 0 = крутиться без кінця

    def test_cpu_mode_and_forced_encoders(self):
        src = os.path.join(self.tmp, "enc.mp4")
        _ff("-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", src)
        info = dc_core.ffprobe_info(src)
        dc_core.configure({"encoder": "cpu"})
        try:
            self.assertEqual(dc_core.active_hw(), "")
            out = os.path.join(self.tmp, "cpu.mp4")
            ok, msg, mb = dc_core.compress(src, out, 0.5, 0, 0, info)
            self.assertTrue(ok, msg)
            self.assertLessEqual(mb, dc_core.target_ceiling(0.5))
        finally:
            dc_core.configure({})
        hw = dc_core.hw_encoder()
        if hw:
            out = os.path.join(self.tmp, "gpu.mp4")
            ok, msg, mb = dc_core.compress(src, out, 0.5, 0, 0, info, force_enc=hw)
            self.assertTrue(ok, msg)
            self.assertLessEqual(mb, dc_core.target_ceiling(0.5))
            self.assertEqual(_probe(out, "stream=pix_fmt"), "yuv420p")

    def test_auto_mode_follows_benchmark(self):
        dc_core.configure({"encoder": "auto", "encoder_best": "x264"})
        try:
            self.assertEqual(dc_core.active_hw(), "")
        finally:
            dc_core.configure({})

    def test_big_image_fits_limit(self):
        src = os.path.join(self.tmp, "noise.png")
        _ff("-f", "lavfi", "-i", "nullsrc=s=2400x1800,geq=random(1)*255:128:128", "-frames:v", "1", src)
        out = os.path.join(self.tmp, "noise.webp")
        ok, msg, mb = media.compress_image(src, out, 0.5)
        self.assertTrue(ok, msg)
        self.assertLessEqual(mb, dc_core.target_ceiling(0.5))


@unittest.skipUnless(HAVE_FF, "ffmpeg not found")
class RegressionTests(unittest.TestCase):
    """Баги, знайдені 2026-12-22 — кожен тут падав до виправлення."""

    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="dac_reg_")
        cls.base = os.path.join(cls.d, "b.mp4")
        _ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=4", "-f", "lavfi", "-i", "sine=d=4",
            "-c:v", "libx264", "-b:v", "12M", "-pix_fmt", "yuv420p", "-c:a", "aac", cls.base)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def p(self, n):
        return os.path.join(self.d, n)

    def test_gif_always_fits_limit(self):
        src, out = self.p("noise.mp4"), self.p("noise.gif")
        _ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=6", "-vf", "noise=alls=40:allf=t",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", src)
        for limit in (5, 2, 1):
            ok, msg, mb = dc_core.export_gif(src, out, [(0, 6)], limit)
            self.assertTrue(ok, msg)
            self.assertLessEqual(os.path.getsize(out), limit * 1024 * 1024)
            self.assertGreater(mb, limit * 0.5)      # і не псуємо якість більше, ніж треба
        self.assertFalse(os.path.exists(self.p("noise.part.gif")))

    def test_gif_cancel_leaves_nothing(self):
        out = self.p("gifcancel.gif")
        ok, _m, _mb = dc_core.export_gif(self.base, out, [(0, 4)], 20, should_cancel=lambda: True)
        self.assertFalse(ok)
        self.assertEqual([f for f in os.listdir(self.d) if f.startswith("gifcancel")], [])

    def test_rotated_phone_video_scales_short_side(self):
        rot = self.p("rot.mp4")
        _ff("-display_rotation", "90", "-i", self.base, "-c", "copy", rot)
        info = dc_core.ffprobe_info(rot)
        self.assertEqual((info["width"], info["height"]), (720, 1280))
        for enc in ("x264", None):
            out = self.p("rot_out.mp4")
            ok, msg, _ = dc_core.compress(rot, out, 2, 360, 96, info, force_enc=enc)
            self.assertTrue(ok, msg)
            i = dc_core.ffprobe_info(out)
            self.assertEqual((i["width"], i["height"]), (360, 640), enc)

    def test_webm_without_duration(self):
        w = self.p("live.webm")
        with open(w, "wb") as f:
            subprocess.run(["ffmpeg", "-v", "error", "-i", self.base, "-c:v", "libvpx", "-deadline", "realtime",
                            "-cpu-used", "8", "-an", "-live", "1", "-f", "webm", "pipe:1"], stdout=f,
                           check=True, creationflags=dc_core.NO_WINDOW)
        self.assertAlmostEqual(dc_core.ffprobe_info(w)["duration"], 4, delta=0.3)

    def test_broken_file_has_zero_duration(self):
        b = self.p("broken.mp4")
        with open(b, "wb") as f:
            f.write(b"not a video" * 100)
        self.assertEqual(dc_core.ffprobe_info(b)["duration"], 0)

    def test_audio_never_reports_ok_over_limit(self):
        a = self.p("long.m4a")
        _ff("-f", "lavfi", "-i", "anoisesrc=d=1800:c=pink", "-ac", "1", "-ar", "16000", "-b:a", "24k", a)
        out = self.p("long.mp3")
        ok, msg, mb = media.compress_audio(a, out, 5)                 # 30 хв у 5 МБ — ~22 kbps, влазить
        self.assertTrue(ok, msg)
        self.assertLessEqual(os.path.getsize(out) / 1048576, 5)
        self.assertFalse(media.compress_audio(a, self.p("no.mp3"), 1)[0])   # у 1 МБ — чесна відмова
        self.assertFalse(os.path.exists(self.p("no.mp3")))

    def test_cancel_leaves_nothing_and_keeps_old_result(self):
        out = self.p("c.mp4")
        with open(out, "wb") as f:
            f.write(b"old")
        n = [0]

        def sc():
            n[0] += 1
            return n[0] > 2
        info = dc_core.ffprobe_info(self.base)
        ok, msg, _ = dc_core.compress(self.base, out, 2, 0, 96, info, should_cancel=sc, force_enc="x264")
        self.assertEqual((ok, msg), (False, dc_core.cancelled_msg()))
        with open(out, "rb") as f:
            self.assertEqual(f.read(), b"old")
        self.assertFalse(os.path.exists(self.p("c.part.mp4")))
        n[0] = 0
        _ok, msg, _ = dc_core.compress_segments(self.base, out, 2, 0, 96, info, [(0, 1), (2, 3)], should_cancel=sc)
        self.assertEqual(msg, dc_core.cancelled_msg())                # а не «не вдалося вирізати»


class PasteTests(unittest.TestCase):
    """Рішення про перехоплення Ctrl+V (без вікон, хуків і справжнього буфера)."""

    def setUp(self):
        import types
        import discord_overlay as o
        self.o = o
        self.w = o.Watcher.__new__(o.Watcher)
        self.w.cfg = {"target_mb": 20}
        self.w._clip_info = {}
        self.w._hit_rest = {}
        self.fake = types.SimpleNamespace(seq=1, files=None)
        self.real = (o.clipboard_files, o.foreground_title)
        o.clipboard_files = lambda: self.fake.files
        o.foreground_title = lambda: (0, "general - Discord")

    def tearDown(self):
        self.o.clipboard_files, self.o.foreground_title = self.real

    def test_other_files_of_the_paste_are_kept(self):
        mb = 1048576
        self.w._clip_entries = lambda: [("a.png", mb, "image"), ("v.mp4", 50 * mb, "video"),
                                        ("doc.pdf", mb, ""), ("w.mp4", 90 * mb, "video")]
        hit = self.w._should_intercept()
        self.assertEqual((hit[1], hit[4]), ("v.mp4", "big"))
        self.assertEqual(self.w._hit_rest["extra"], ["a.png", "doc.pdf"])
        self.assertEqual([e[0] for e in self.w._hit_rest["big"]], ["w.mp4"])

    def test_own_windows_are_not_discord(self):
        self.assertFalse(self.w._paste_target(0, "Discord Auto-Compress"))
        self.assertFalse(self.w._paste_target(0, "Notepad"))
        self.assertTrue(self.w._paste_target(0, "#general | Server - Discord"))

    def test_busy_clipboard_is_not_remembered_as_empty(self):
        import time

        class Stop(BaseException):
            pass
        calls = [None, ["x.mp4"]]
        self.o.clipboard_files = lambda: calls.pop(0)
        self.w._scan_files = lambda f: list(f)
        real, ticks = time.sleep, [0]

        def fake_sleep(_s):
            ticks[0] += 1
            if ticks[0] == 1:
                self.assertNotIn("entries", self.w._clip_info)
            else:
                raise Stop
        time.sleep = fake_sleep
        try:
            with self.assertRaises(Stop):
                self.w._clip_watch()
        finally:
            time.sleep = real
        self.assertEqual(self.w._clip_info["entries"], ["x.mp4"])


class RestartTests(unittest.TestCase):
    """Виліт 2026-12-22: перезапуск з відкритим редактором і «зникла» програма після нього."""

    def _watcher(self):
        import types
        import discord_overlay as o
        w = types.SimpleNamespace(overlay_open=True, restarts=0, later=[])
        w.root = types.SimpleNamespace(winfo_children=lambda: [],
                                       after=lambda ms, fn: w.later.append(fn))
        w.restart_app = lambda: setattr(w, "restarts", w.restarts + 1)
        for n in ("app_busy", "restart_when_idle", "_restart_wait"):
            setattr(w, n, types.MethodType(getattr(o.Watcher, n), w))
        return w

    def test_never_restarts_while_editor_is_open(self):
        w = self._watcher()
        self.assertTrue(w.restart_when_idle())
        self.assertTrue(w.restart_when_idle())       # друге натискання не плодить таймерів
        self.assertEqual(len(w.later), 1)
        for _ in range(200):
            w.later.pop()()
        self.assertEqual(w.restarts, 0)
        w.overlay_open = False
        for _ in range(10):
            if w.later:
                w.later.pop()()
        self.assertEqual(w.restarts, 1)

    def test_restarts_at_once_when_idle(self):
        w = self._watcher()
        w.overlay_open = False
        self.assertFalse(w.restart_when_idle())
        self.assertEqual(w.restarts, 1)

    def test_ipv4_goes_first(self):
        import socket
        import update
        real, v6, v4 = socket.getaddrinfo, (socket.AF_INET6, "a"), (socket.AF_INET, "b")
        try:
            socket.getaddrinfo = lambda *a, **k: [v6, v4]
            update.prefer_ipv4()
            self.assertEqual(socket.getaddrinfo("x", 1), [v4, v6])
        finally:
            socket.getaddrinfo = real

    def test_restart_skips_launcher_download(self):
        import time
        import discord_overlay as o
        import launcher
        t = time.time()
        old, launcher.REPO_RAW = launcher.REPO_RAW, o.SKIP_SYNC
        try:
            self.assertEqual(launcher.sync_code(tempfile.gettempdir()), -1)
        finally:
            launcher.REPO_RAW = old
        self.assertLess(time.time() - t, 1)


class ExeUpdateTests(unittest.TestCase):
    """Програма сама замінює старий exe; за будь-якого збою лишається старий."""

    def setUp(self):
        import hashlib
        import pathlib
        import exe_update as x
        self.x, self.d = x, tempfile.mkdtemp(prefix="dac_exe_")
        self.exe, src = os.path.join(self.d, "App.exe"), os.path.join(self.d, "src.bin")
        self.saved = (x.URL, x.SIZE, x.SHA256, x._runs)
        for p, data in ((self.exe, b"old"), (src, b"new")):
            with open(p, "wb") as f:
                f.write(data)
        x.URL, x.SIZE = pathlib.Path(src).as_uri(), 3
        x.SHA256, x._runs = hashlib.sha256(b"new").hexdigest(), lambda e: True

    def tearDown(self):
        self.x.URL, self.x.SIZE, self.x.SHA256, self.x._runs = self.saved
        shutil.rmtree(self.d, ignore_errors=True)

    def content(self):
        with open(self.exe, "rb") as f:
            return f.read()

    def test_replaces_and_then_rests(self):
        self.assertTrue(self.x.prepare(self.exe))
        self.assertEqual(self.content(), b"old")         # до перезапуску нічого не міняємо
        self.assertTrue(self.x.swap(self.exe))
        self.assertEqual(self.content(), b"new")
        self.assertFalse(self.x.prepare(self.exe))
        self.assertFalse(self.x.swap(self.exe))
        self.assertEqual(sorted(os.listdir(self.d)), ["App.exe", "src.bin"])

    def test_damaged_download_keeps_old(self):
        self.x.SHA256 = "0" * 64
        self.assertFalse(self.x.prepare(self.exe))
        self.assertFalse(self.x.swap(self.exe))
        self.assertEqual(self.content(), b"old")
        self.assertFalse(os.path.exists(os.path.join(self.d, "App.new.exe")))

    def test_exe_that_does_not_start_is_not_used_nor_retried(self):
        runs = []
        self.x._runs = lambda e: runs.append(e)
        self.assertFalse(self.x.prepare(self.exe))
        self.assertFalse(self.x.prepare(self.exe))
        self.assertFalse(self.x.swap(self.exe))
        self.assertEqual((self.content(), len(runs)), (b"old", 1))


class SpeedTestTests(unittest.TestCase):
    """Тест швидкодії міряє той енкодер, яким програма справді стискає."""

    def setUp(self):
        self.saved = (dc_core.active_hw, dc_core.compress)

    def tearDown(self):
        dc_core.active_hw, dc_core.compress = self.saved

    def run_with(self, hw, works=("x264", "h264_amf")):
        import optimize_test
        used = []
        dc_core.active_hw = lambda: hw
        dc_core.compress = lambda *a, force_enc=None, **k: used.append(force_enc) or (force_enc in works, "", 1)
        text = " ".join(t for _i, t in optimize_test.run(lang="en")["lines"])
        return used, text

    @unittest.skipUnless(HAVE_FF, "ffmpeg")
    def test_uses_the_real_encoder(self):
        self.assertEqual(self.run_with("h264_amf")[0], ["h264_amf"])
        self.assertIn("(graphics card)", self.run_with("h264_amf")[1])
        self.assertIn("(processor)", self.run_with("")[1])
        used, text = self.run_with("h264_amf", works=("x264",))      # відеокарта не змогла -> процесор
        self.assertEqual(used, ["h264_amf", "x264"])
        self.assertIn("(processor)", text)


if __name__ == "__main__":
    unittest.main()
