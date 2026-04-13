#!/usr/bin/env python3
import csv
import random
import shlex
import subprocess
import sys
from pathlib import Path

SUPPORTED_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".MOV"}
SUB_EXTS = {".srt", ".ass", ".vtt"}


def run_cmd(cmd):
    print("\n[RUN]", " ".join(shlex.quote(str(c)) for c in cmd))
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print(f"[ERROR] Exit code: {result.returncode}")
    return result.returncode == 0


def check_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        try:
            subprocess.run(
                [tool, "-version"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
        except Exception:
            return False
    return True


def ask(prompt, default=None):
    if default is not None:
        val = input(f"{prompt} [{default}]: ").strip()
        return val if val else default
    return input(f"{prompt}: ").strip()


def ask_int(prompt, default):
    while True:
        try:
            return int(ask(prompt, str(default)))
        except ValueError:
            print("Masukkan angka yang valid.")


def ask_float(prompt, default):
    while True:
        try:
            return float(ask(prompt, str(default)))
        except ValueError:
            print("Masukkan angka yang valid.")


def ask_yes_no(prompt, default=True):
    default_text = "y" if default else "n"
    while True:
        v = ask(f"{prompt} (y/n)", default_text).lower()
        if v in {"y", "yes", "1"}:
            return True
        if v in {"n", "no", "0"}:
            return False
        print("Jawab y atau n.")


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def safe_name(text):
    out = []
    for ch in text:
        if ch.isalnum() or ch in ("-", "_"):
            out.append(ch)
        elif ch in (" ", "."):
            out.append("_")
    cleaned = "".join(out).strip("_")
    return cleaned or "output"


def escape_drawtext(text):
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace(",", "\\,")
        .replace("[", "\\[")
        .replace("]", "\\]")
        .replace("%", "\\%")
    )


def get_video_files(input_dir, recursive=False, name_contains=""):
    base = Path(input_dir)
    if not base.exists():
        return []

    if recursive:
        files = [p for p in base.rglob("*") if p.is_file()]
    else:
        files = [p for p in base.iterdir() if p.is_file()]

    out = []
    for p in sorted(files):
        if p.suffix.lower() not in SUPPORTED_EXTS:
            continue
        if name_contains and name_contains.lower() not in p.name.lower():
            continue
        out.append(p)
    return out


def ffprobe_duration(video_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return None
    try:
        return float(res.stdout.strip())
    except ValueError:
        return None


def read_csv_text_map(csv_path):
    mapping = {}
    random_pool = []

    path = Path(csv_path)
    if not path.exists():
        return mapping, random_pool

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = {h.lower(): h for h in (reader.fieldnames or [])}

        file_col = headers.get("filename") or headers.get("file") or headers.get("name")
        text_col = headers.get("text") or headers.get("caption") or headers.get("title")

        if not text_col:
            return mapping, random_pool

        for row in reader:
            text_val = (row.get(text_col) or "").strip()
            if not text_val:
                continue

            random_pool.append(text_val)

            if file_col:
                fname = (row.get(file_col) or "").strip()
                if fname:
                    mapping[fname] = text_val
                    mapping[Path(fname).stem] = text_val

    return mapping, random_pool


def calc_watermark_scale_px(output_w, percent):
    return max(32, int(output_w * percent / 100.0))


def calc_overlay_pos(pos, margin=20):
    pos_map = {
        "top-left": f"{margin}:{margin}",
        "top-right": f"W-w-{margin}:{margin}",
        "bottom-left": f"{margin}:H-h-{margin}",
        "bottom-right": f"W-w-{margin}:H-h-{margin}",
        "center": "(W-w)/2:(H-h)/2",
    }
    return pos_map.get(pos, pos_map["bottom-right"])


def detect_subtitle_for_video(video_path, subtitle_mode, subtitle_dir=""):
    if subtitle_mode == "none":
        return None

    if subtitle_mode == "auto_same_name":
        for ext in SUB_EXTS:
            sub = video_path.with_suffix(ext)
            if sub.exists():
                return sub
        return None

    if subtitle_mode == "from_folder":
        sdir = Path(subtitle_dir)
        for ext in SUB_EXTS:
            sub = sdir / f"{video_path.stem}{ext}"
            if sub.exists():
                return sub
        return None

    return None


def build_base_canvas(mode, out_w, out_h, blur_strength):
    mode = mode.lower()

    if mode in {"portrait_blur", "landscape_blur", "custom_blur"}:
        return (
            f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
            f"crop={out_w}:{out_h},boxblur={blur_strength}:10[bg];"
            f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2[base]"
        )

    if mode in {"portrait_clean", "landscape_clean", "custom_clean"}:
        return (
            f"color=c=black:s={out_w}x{out_h}:d=1[bg];"
            f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2[base]"
        )

    if mode == "portrait_crop_fill":
        return (
            f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
            f"crop={out_w}:{out_h}[base]"
        )

    if mode == "landscape_crop_fill":
        return (
            f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
            f"crop={out_w}:{out_h}[base]"
        )

    raise ValueError(f"Mode tidak dikenal: {mode}")


def build_filter_complex(
    mode,
    out_w,
    out_h,
    blur_strength=20,
    text_enabled=False,
    text_content="",
    text_size=48,
    text_color="white",
    text_x="(w-text_w)/2",
    text_y="h-100",
    box_enabled=True,
    box_color="black@0.35",
    watermark_enabled=False,
    watermark_scale_px=180,
    watermark_pos="bottom-right",
    subtitle_path=None,
    fade_in=0.0,
    fade_out=0.0,
    video_duration=None,
):
    chain = build_base_canvas(mode, out_w, out_h, blur_strength)
    last = "base"

    if subtitle_path:
        sub_escaped = str(subtitle_path).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        chain += f";[{last}]subtitles='{sub_escaped}'[vsub]"
        last = "vsub"

    if watermark_enabled:
        overlay_pos = calc_overlay_pos(watermark_pos)
        chain += f";[1:v]scale={watermark_scale_px}:-1[wm];[{last}][wm]overlay={overlay_pos}[vwm]"
        last = "vwm"

    if text_enabled and text_content:
        drawtext = (
            f"drawtext=text='{escape_drawtext(text_content)}':"
            f"fontcolor={text_color}:fontsize={text_size}:"
            f"x={text_x}:y={text_y}"
        )
        if box_enabled:
            drawtext += f":box=1:boxcolor={box_color}:boxborderw=12"

        chain += f";[{last}]{drawtext}[vtxt]"
        last = "vtxt"

    if fade_in > 0:
        chain += f";[{last}]fade=t=in:st=0:d={fade_in}[vfi]"
        last = "vfi"

    if fade_out > 0 and video_duration and video_duration > fade_out:
        st = max(0.0, video_duration - fade_out)
        chain += f";[{last}]fade=t=out:st={st:.3f}:d={fade_out}[vfo]"
        last = "vfo"

    return chain, last


def build_output_name(video_path, suffix):
    stem = safe_name(video_path.stem)
    return f"{stem}_{safe_name(suffix)}.mp4"


def process_single_video(video_path, output_dir, settings):
    duration = ffprobe_duration(video_path)
    subtitle_path = detect_subtitle_for_video(
        video_path,
        settings["subtitle_mode"],
        settings["subtitle_dir"],
    )

    text_value = settings["text_content"]
    if settings["text_from_csv"]:
        mapped = settings["csv_map"].get(video_path.name) or settings["csv_map"].get(video_path.stem)
        if mapped:
            text_value = mapped
        elif settings["csv_random_pool"]:
            text_value = random.choice(settings["csv_random_pool"])

    filter_complex, last_label = build_filter_complex(
        mode=settings["mode"],
        out_w=settings["out_w"],
        out_h=settings["out_h"],
        blur_strength=settings["blur_strength"],
        text_enabled=settings["text_enabled"],
        text_content=text_value,
        text_size=settings["text_size"],
        text_color=settings["text_color"],
        text_x=settings["text_x"],
        text_y=settings["text_y"],
        box_enabled=settings["box_enabled"],
        box_color=settings["box_color"],
        watermark_enabled=settings["watermark_enabled"],
        watermark_scale_px=settings["watermark_scale_px"],
        watermark_pos=settings["watermark_pos"],
        subtitle_path=subtitle_path,
        fade_in=settings["fade_in"],
        fade_out=settings["fade_out"],
        video_duration=duration,
    )

    output_name = build_output_name(video_path, settings["suffix"])
    output_path = Path(output_dir) / output_name

    cmd = ["ffmpeg", "-y", "-i", str(video_path)]

    if settings["watermark_enabled"]:
        cmd += ["-i", settings["watermark_path"]]

    cmd += [
        "-filter_complex", filter_complex,
        "-map", f"[{last_label}]",
        "-map", "0:a?",
    ]

    if settings["fade_in"] > 0 or settings["fade_out"] > 0:
        afilters = []
        if settings["fade_in"] > 0:
            afilters.append(f"afade=t=in:st=0:d={settings['fade_in']}")
        if settings["fade_out"] > 0 and duration and duration > settings["fade_out"]:
            st = max(0.0, duration - settings["fade_out"])
            afilters.append(f"afade=t=out:st={st:.3f}:d={settings['fade_out']}")
        if afilters:
            cmd += ["-af", ",".join(afilters)]

    cmd += [
        "-c:v", "libx264",
        "-preset", settings["preset"],
        "-crf", str(settings["crf"]),
        "-c:a", "aac",
        "-b:a", settings["audio_bitrate"],
        "-movflags", "+faststart",
        str(output_path),
    ]

    return run_cmd(cmd), output_path


def process_bulk(settings):
    ensure_dir(settings["output_dir"])

    files = get_video_files(
        settings["input_dir"],
        recursive=settings["recursive"],
        name_contains=settings["name_contains"],
    )

    if not files:
        print("Tidak ada file video yang ditemukan di folder input.")
        return

    print(f"\nDitemukan {len(files)} file video:")
    for p in files:
        print(f" - {p.name}")

    print(f"\nInput otomatis : {settings['input_dir']}")
    print(f"Output otomatis: {settings['output_dir']}\n")

    for i, video in enumerate(files, start=1):
        print(f"[{i}/{len(files)}] Processing: {video}")
        ok, out_path = process_single_video(video, settings["output_dir"], settings)
        if ok:
            print(f"[OK] {out_path.name}\n")
        else:
            print(f"[FAIL] {video.name}\n")


def concat_videos(input_dir, output_path, recursive=False, name_contains=""):
    files = get_video_files(input_dir, recursive=recursive, name_contains=name_contains)
    if not files:
        print("Tidak ada video untuk digabung.")
        return

    list_path = Path(output_path).with_suffix(".txt")
    with open(list_path, "w", encoding="utf-8") as f:
        for p in files:
            safe_path = str(p.resolve()).replace("'", "'\\''")
            f.write(f"file '{safe_path}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(list_path),
        "-c", "copy",
        str(output_path),
    ]

    ok = run_cmd(cmd)
    if ok:
        print(f"[OK] Gabungan selesai: {output_path}")
    else:
        print("[FAIL] Gagal gabung video. Biasanya karena codec/fps/audio tidak seragam.")


def trim_and_concat_intro_outro(source_video, output_video, intro_path="", outro_path="", crf=20, preset="fast"):
    inputs = []
    labels = []
    idx = 0

    if intro_path:
        inputs += ["-i", intro_path]
        labels.append(idx)
        idx += 1

    inputs += ["-i", source_video]
    labels.append(idx)
    idx += 1

    if outro_path:
        inputs += ["-i", outro_path]
        labels.append(idx)

    n = len(labels)
    parts = []
    for i in labels:
        parts.append(f"[{i}:v:0][{i}:a:0]")

    filter_complex = "".join(parts) + f"concat=n={n}:v=1:a=1[v][a]"

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "[a]",
        "-c:v", "libx264",
        "-crf", str(crf),
        "-preset", preset,
        "-c:a", "aac",
        "-b:a", "192k",
        str(output_video),
    ]
    return run_cmd(cmd)


def read_mode(choice):
    modes = {
        "1": ("portrait_blur", 1080, 1920),
        "2": ("portrait_clean", 1080, 1920),
        "3": ("landscape_blur", 1920, 1080),
        "4": ("landscape_clean", 1920, 1080),
        "5": ("portrait_crop_fill", 1080, 1920),
        "6": ("landscape_crop_fill", 1920, 1080),
        "7": ("custom_blur", None, None),
        "8": ("custom_clean", None, None),
    }
    return modes.get(choice)


def print_main_menu():
    print("=" * 72)
    print("BULK FFMPEG MENU AUTO INPUT/OUTPUT")
    print("=" * 72)
    print("1. Portrait + padding blur")
    print("2. Portrait + padding hitam")
    print("3. Landscape + padding blur")
    print("4. Landscape + padding hitam")
    print("5. Crop fill portrait")
    print("6. Crop fill landscape")
    print("7. Custom size + blur")
    print("8. Custom size + non-blur")
    print("9. Gabung semua video dalam folder input")
    print("10. Tambah intro/outro ke satu video")
    print("0. Keluar")
    print("=" * 72)


def collect_common_settings(mode, out_w, out_h):
    base_dir = Path(__file__).resolve().parent
    input_dir = str(base_dir / "input")
    output_dir = str(base_dir / "output")
    subtitle_dir = str(base_dir / "subtitle")
    watermark_path = str(base_dir / "watermark.png")
    text_csv_path = str(base_dir / "text.csv")

    ensure_dir(output_dir)

    print(f"Input otomatis : {input_dir}")
    print(f"Output otomatis: {output_dir}")

    recursive = ask_yes_no("Scan subfolder juga", False)
    name_contains = ask("Proses hanya nama file yang mengandung teks ini", "")

    if out_w is None or out_h is None:
        out_w = ask_int("Custom width", 1920)
        out_h = ask_int("Custom height", 1080)

    settings = {
        "mode": mode,
        "input_dir": input_dir,
        "output_dir": output_dir,
        "recursive": recursive,
        "name_contains": name_contains,
        "out_w": out_w,
        "out_h": out_h,
        "crf": ask_int("CRF kualitas", 20),
        "preset": ask("Preset encode", "fast"),
        "audio_bitrate": ask("Audio bitrate", "192k"),
        "blur_strength": ask_int("Blur strength", 20),
        "suffix": safe_name(mode),
        "text_enabled": False,
        "text_content": "",
        "text_size": 48,
        "text_color": "white",
        "text_x": "(w-text_w)/2",
        "text_y": "h-100",
        "box_enabled": True,
        "box_color": "black@0.35",
        "watermark_enabled": False,
        "watermark_path": watermark_path,
        "watermark_scale_px": 180,
        "watermark_pos": "bottom-right",
        "subtitle_mode": "none",
        "subtitle_dir": subtitle_dir,
        "fade_in": 0.0,
        "fade_out": 0.0,
        "text_from_csv": False,
        "csv_map": {},
        "csv_random_pool": [],
    }

    if ask_yes_no("Tambah fade in/out", False):
        settings["fade_in"] = ask_float("Fade in duration detik", 0.5)
        settings["fade_out"] = ask_float("Fade out duration detik", 0.5)

    if ask_yes_no("Burn-in subtitle", False):
        print("1. Auto cari subtitle dengan nama file yang sama")
        print("2. Ambil subtitle dari folder subtitle/")
        sub_choice = ask("Pilih mode subtitle", "1")
        if sub_choice == "1":
            settings["subtitle_mode"] = "auto_same_name"
        else:
            settings["subtitle_mode"] = "from_folder"

    if ask_yes_no("Tambah text", False):
        settings["text_enabled"] = True

        if ask_yes_no("Ambil text random/per-file dari text.csv", False):
            settings["text_from_csv"] = True
            settings["csv_map"], settings["csv_random_pool"] = read_csv_text_map(text_csv_path)
            if not settings["csv_map"] and not settings["csv_random_pool"]:
                print(f"[INFO] text.csv tidak ditemukan atau kosong: {text_csv_path}")
        else:
            settings["text_content"] = ask("Isi text", "Sample Text")

        settings["text_size"] = ask_int("Ukuran text", 48)
        settings["text_color"] = ask("Warna text", "white")
        settings["text_x"] = ask("Posisi X text", "(w-text_w)/2")
        settings["text_y"] = ask("Posisi Y text", "h-100")
        settings["box_enabled"] = ask_yes_no("Pakai box background text", True)
        if settings["box_enabled"]:
            settings["box_color"] = ask("Warna box text", "black@0.35")

    if ask_yes_no("Tambah watermark", False):
        settings["watermark_enabled"] = True
        if not Path(settings["watermark_path"]).exists():
            print(f"[INFO] watermark.png tidak ditemukan di: {settings['watermark_path']}")
        wm_percent = ask_float("Lebar watermark (% dari lebar output)", 12.0)
        settings["watermark_scale_px"] = calc_watermark_scale_px(settings["out_w"], wm_percent)
        settings["watermark_pos"] = ask("Posisi watermark", "bottom-right")

    return settings


def main():
    if not check_ffmpeg():
        print("FFmpeg / FFprobe tidak ditemukan di PATH.")
        print("Install FFmpeg dulu lalu pastikan ffmpeg dan ffprobe bisa dipanggil dari terminal.")
        sys.exit(1)

    base_dir = Path(__file__).resolve().parent
    ensure_dir(base_dir / "input")
    ensure_dir(base_dir / "output")

    while True:
        print_main_menu()
        choice = ask("Pilih menu", "0")

        if choice == "0":
            print("Selesai.")
            break

        if choice in {"1", "2", "3", "4", "5", "6", "7", "8"}:
            picked = read_mode(choice)
            if not picked:
                print("Pilihan tidak valid.\n")
                continue

            mode, out_w, out_h = picked
            settings = collect_common_settings(mode, out_w, out_h)

            if settings["watermark_enabled"] and not Path(settings["watermark_path"]).exists():
                print("File watermark tidak ditemukan.\n")
                continue

            process_bulk(settings)
            print("\nBatch selesai.\n")
            continue

        if choice == "9":
            input_dir = str(base_dir / "input")
            output_path = str(base_dir / "output" / "merged.mp4")
            ensure_dir(base_dir / "output")

            print(f"Input otomatis : {input_dir}")
            print(f"Output otomatis: {output_path}")

            recursive = ask_yes_no("Scan subfolder juga", False)
            name_contains = ask("Gabung hanya nama file yang mengandung teks ini", "")

            concat_videos(input_dir, output_path, recursive=recursive, name_contains=name_contains)
            print()
            continue

        if choice == "10":
            source_video = ask("Path video utama", str(base_dir / "input" / "video.mp4"))
            output_video = str(base_dir / "output" / "video_intro_outro.mp4")
            intro_path = ask("Path intro (kosongkan kalau tidak ada)", "")
            outro_path = ask("Path outro (kosongkan kalau tidak ada)", "")
            crf = ask_int("CRF kualitas", 20)
            preset = ask("Preset encode", "fast")

            ok = trim_and_concat_intro_outro(
                source_video,
                output_video,
                intro_path,
                outro_path,
                crf,
                preset,
            )
            print("[OK]\n" if ok else "[FAIL]\n")
            continue

        print("Pilihan tidak valid.\n")


if __name__ == "__main__":
    main()
