#!/usr/bin/env python3
"""Instala os programas escolhidos e fixa na barra do Cinnamon."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from catalog import by_id

HERE = Path(__file__).resolve().parent
ROOT_HELPER = HERE / "root-helper.sh"
HOME = Path.home()
ALWAYS_PINS = [
    "nemo.desktop",
    "org.gnome.Terminal.desktop",
    "cinnamon-settings.desktop",
]
ANTIGRAVITY_DESKTOP = HOME / ".local/share/applications/antigravity-ide.desktop"
PHOTOCRAFT_API = "https://api.github.com/repos/storytold/photocraft/releases/latest"


def _run(cmd, log, check=True, **kw):
    log("$ " + " ".join(str(c) for c in cmd))
    env = os.environ.copy()
    env.setdefault("DEBIAN_FRONTEND", "noninteractive")
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env,
        **kw,
    )
    if proc.stdout:
        for line in proc.stdout.strip().splitlines()[-12:]:
            log("  " + line)
    if check and proc.returncode != 0:
        raise RuntimeError(f"comando falhou ({proc.returncode}): {cmd[0]}")
    return proc


def _pkexec(args, log):
    cmd = ["pkexec", str(ROOT_HELPER), *args]
    return _run(cmd, log)


def pkg_installed(pkg: str) -> bool:
    proc = subprocess.run(
        ["dpkg-query", "-W", "-f=${Status}", pkg],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    return proc.returncode == 0 and "install ok installed" in proc.stdout


def flatpak_installed(app_id: str) -> bool:
    proc = subprocess.run(
        ["flatpak", "list", "--app", "--columns=application"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if proc.returncode != 0:
        return False
    return app_id in proc.stdout.split()


def download(url: str, dest: Path, log) -> Path:
    log(f"baixando {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "mint-win11-cinnamon"})
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out)
    log(f"salvo em {dest.name} ({dest.stat().st_size // 1024} KB)")
    return dest


def photocraft_deb_url(log) -> str:
    req = urllib.request.Request(
        PHOTOCRAFT_API,
        headers={"User-Agent": "mint-win11-cinnamon", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    for asset in data.get("assets", []):
        name = asset.get("name") or ""
        if name.endswith("linux-x86_64.deb"):
            return asset["browser_download_url"]
    raise RuntimeError("não achei o .deb do PhotoCraft no GitHub")


def ensure_flathub(log):
    if shutil.which("flatpak") is None:
        log("instalando o Flatpak...")
        _pkexec(["apt", "flatpak"], log)
    _run(
        [
            "flatpak",
            "remote-add",
            "--if-not-exists",
            "--user",
            "flathub",
            "https://dl.flathub.org/repo/flathub.flatpakrepo",
        ],
        log,
        check=False,
    )


def pin_desktops(pins: list[str], log):
    path = HOME / ".config/cinnamon/spices/grouped-window-list@cinnamon.org/2.json"
    if not path.exists():
        log("barra do Cinnamon ainda não tem config — pulando o pin")
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    current = list(data.get("pinned-apps", {}).get("value") or [])
    for item in ALWAYS_PINS + pins:
        if item not in current:
            current.append(item)
    data.setdefault("pinned-apps", {})["value"] = current
    path.write_text(json.dumps(data, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    log("ícones adicionados na barra")


def write_antigravity_desktop():
    ANTIGRAVITY_DESKTOP.parent.mkdir(parents=True, exist_ok=True)
    exe = "/opt/antigravity-ide/antigravity-ide"
    if not Path(exe).exists():
        found = list(Path("/opt/antigravity-ide").rglob("antigravity-ide"))
        if found:
            exe = str(found[0])
    ANTIGRAVITY_DESKTOP.write_text(
        "\n".join(
            [
                "[Desktop Entry]",
                "Name=Antigravity IDE",
                f"Exec={exe} %U",
                "Icon=antigravity-ide",
                "Type=Application",
                "Categories=Development;IDE;",
                "StartupWMClass=Antigravity",
                "",
            ]
        ),
        encoding="utf-8",
    )


def reload_cinnamon(log):
    proc = subprocess.run(
        [
            "dbus-send",
            "--session",
            "--type=method_call",
            "--dest=org.Cinnamon",
            "/org/Cinnamon",
            "org.Cinnamon.Eval",
            "string:global.reexec_self()",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if proc.returncode == 0:
        log("Cinnamon recarregado (barra atualizada)")
    else:
        log("se a barra não mudar: Alt+F2, digite r, Enter")


def already_ok(app: dict) -> bool:
    pkg = app.get("pkg")
    if pkg and pkg_installed(pkg):
        return True
    fid = app.get("flatpak")
    if fid and flatpak_installed(fid):
        return True
    if app["id"] == "antigravity" and Path("/opt/antigravity-ide/antigravity-ide").exists():
        return True
    if app["id"] == "virt-manager" and shutil.which("virt-manager"):
        return True
    return False


def run(selected_ids: list[str], log) -> list[str]:
    """Instala a seleção. Retorna os pins para a barra."""
    ROOT_HELPER.chmod(0o755)
    apps = [by_id(i) for i in selected_ids]
    apps = [a for a in apps if a]
    pins = []
    tmp = Path(tempfile.mkdtemp(prefix="mint-win11-apps-"))
    apt_pkgs = []
    deb_files = []
    need_brave = False
    need_cursor = False
    need_flatpak = []
    antigravity_archive = None
    errors = []

    try:
        for app in apps:
            name = app["name"]
            pins.append(app["pin"])
            if already_ok(app):
                log(f"{name}: já estava instalado")
                continue
            kind = app["kind"]
            try:
                if kind == "apt":
                    apt_pkgs.append(app["pkg"])
                elif kind == "brave":
                    need_brave = True
                    apt_pkgs.append(app["pkg"])
                elif kind == "cursor":
                    need_cursor = True
                    apt_pkgs.append(app["pkg"])
                elif kind == "flatpak":
                    need_flatpak.append(app)
                elif kind == "deb":
                    dest = tmp / f"{app['id']}.deb"
                    download(app["url"], dest, log)
                    deb_files.append(dest)
                elif kind == "photocraft":
                    url = photocraft_deb_url(log)
                    dest = tmp / "photocraft.deb"
                    download(url, dest, log)
                    deb_files.append(dest)
                elif kind == "antigravity":
                    log("Antigravity: baixe o Linux x64 em https://antigravity.google/download")
                    log("se já estiver em /opt/antigravity-ide, só o atalho será criado")
                    if Path("/opt/antigravity-ide/antigravity-ide").exists():
                        write_antigravity_desktop()
                    else:
                        errors.append(
                            "Antigravity IDE não foi baixado automaticamente "
                            "(precisa do arquivo no site da Google)."
                        )
                else:
                    errors.append(f"{name}: tipo de instalação desconhecido")
            except Exception as exc:
                errors.append(f"{name}: {exc}")
                log(f"ERRO {name}: {exc}")

        setup = ["setup"]
        if need_brave and not pkg_installed("brave-browser"):
            setup.append("--brave-repo")
        if need_cursor and not pkg_installed("cursor"):
            setup.append("--cursor-repo")
        if apt_pkgs:
            setup += ["--apt", *apt_pkgs]
        if deb_files:
            setup += ["--deb", *[str(p) for p in deb_files]]
        if len(setup) > 1:
            log("instalando (vai pedir a senha do Linux uma vez)...")
            _pkexec(setup, log)

        if need_flatpak:
            ensure_flathub(log)
            for app in need_flatpak:
                if flatpak_installed(app["flatpak"]):
                    log(f"{app['name']}: já estava no Flatpak")
                    continue
                log(f"Flatpak: {app['name']}")
                _run(
                    [
                        "flatpak",
                        "install",
                        "-y",
                        "--user",
                        "flathub",
                        app["flatpak"],
                    ],
                    log,
                )

        if Path("/opt/antigravity-ide").exists() and "antigravity" in selected_ids:
            write_antigravity_desktop()

        pin_desktops(pins, log)
        reload_cinnamon(log)
        if errors:
            log("alguns itens não instalaram:")
            for err in errors:
                log("  • " + err)
        else:
            log("pronto")
        return pins
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
