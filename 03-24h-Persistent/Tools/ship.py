"""Assemble the public Windows archive from an already exported project.
The development tree and test data never enter the archive.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

BASE = Path(__file__).resolve().parents[1]
GAME = BASE / "Build"
ARTIFACTS = ("Zaton.exe", "Zaton.pck", "Godot-LICENSE.txt")


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest().upper()


def disk(path):
    with path.open("rb") as stream:
        return digest(stream)


def controls():
    text = (BASE / "README.md").read_text("utf-8").split("## Материалы проекта")[0]
    intro, keys = text.split("## Управление")
    body = [
        "ЗАТОН · ПОСЛЕДНИЙ РЕЙС",
        "",
        "Распакуйте всю папку и запустите Zaton.exe двойным щелчком.",
        "Оставьте Zaton.pck рядом с Zaton.exe. Дождитесь заполнения шкалы.",
        "Для игры нужна 64-разрядная Windows и видеокарта с поддержкой Vulkan.",
        "",
        intro.split("\n\n")[-2].strip(),
        "",
        "УПРАВЛЕНИЕ",
    ]
    for line in keys.splitlines():
        if line.startswith("|"):
            key, label = (piece.strip() for piece in line.strip("|").split("|"))
            if key not in ("---", "Клавиши"):
                body.append(f"{key:50}{label}")
        elif line.startswith("## "):
            body.append(line[3:].upper())
        else:
            body.append(line.replace("`",""))
    body.extend([
        "Сохраняются настройки. При перезапуске уровень начинается заново.",
        "Полноэкранный режим переключается по F11 или Alt + Enter.",
        "",
        "Движок Godot. Список компонентов и уведомления в Godot-LICENSE.txt.",
        "Голос Нади синтезирован для этой игры в Qwen3-TTS VoiceDesign.",
        "https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
        "",
    ])
    result = "\r\n".join(body)
    if "последний смотритель" not in result or "F3" not in result or "Build/" in result:
        raise ValueError("Check the portable instructions")
    return result.encode("utf-8-sig")


def make(tag, verify, extract):
    version = re.search(r'config/version="([0-9.]+)"', (BASE / "Source/project.godot").read_text("utf-8"))[1]
    archive = BASE / f"Zaton-{version}-Windows-x64.zip"
    qa = BASE / "QA" / tag
    qa.mkdir(exist_ok=True)
    data = controls()
    if not verify:
        with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
            for name in ARTIFACTS:
                z.write(GAME / name, "Zaton/" + name)
            z.writestr("Zaton/README.txt", data)
    expected = {"Zaton/" + f: disk(GAME / f) for f in ARTIFACTS}
    expected["Zaton/README.txt"] = hashlib.sha256(data).hexdigest().upper()
    with zipfile.ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(expected):
            raise ValueError("Unexpected contents in Windows archive")
        if extract:
            (qa / "Zaton").mkdir(exist_ok=False)
        for key, sha in expected.items():
            with z.open(key) as stream:
                if digest(stream) != sha:
                    raise ValueError("Checksum mismatch " + key)
            if extract:
                with z.open(key) as stream, (qa / key).open("xb") as target:
                    shutil.copyfileobj(stream, target)
                if disk(qa / key) != sha:
                    raise ValueError("Extracted file mismatch " + key)
    result = {"sha256": disk(archive), "file": archive.name, "bytes": archive.stat().st_size,
              "contents_sha256": expected}
    (qa / "package.json").write_text(json.dumps(result, indent=2)+"\n","utf-8")
    print("PACKAGE PASS", archive.name, result["bytes"], result["sha256"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--qa", default="package")
    cli.add_argument("--verify", action="store_true")
    cli.add_argument("--extract", action="store_true")
    args = cli.parse_args()
    if not re.fullmatch(r"[a-z0-9_-]+", args.qa):
        cli.error("Use a short QA folder name")
    make(args.qa, args.verify, args.extract)
