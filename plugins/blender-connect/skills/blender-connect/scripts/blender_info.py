"""Fonctions communes : trouver Blender, savoir s'il tourne, lui parler. Bibliotheque standard uniquement."""
import glob
import json
import os
import platform
import re
import shutil
import socket
import subprocess
from pathlib import Path

SYSTEM = platform.system()
IS_WIN, IS_MAC = SYSTEM == "Windows", SYSTEM == "Darwin"
HOST = os.environ.get("BLENDER_MCP_HOST", "localhost")
PORT = int(os.environ.get("BLENDER_MCP_PORT", "9876"))
MIN_VERSION = (5, 1)
REPO_ID = "lab_blender_org"
REPO_URL = "https://lab.blender.org/"


def run(args, timeout=120):
    """Lance une commande ; renvoie (code, texte)."""
    try:
        p = subprocess.run([str(a) for a in args], capture_output=True, stdin=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, f"delai de {timeout} s depasse"
    except OSError as ex:
        return 127, str(ex)
    return p.returncode, (p.stdout + p.stderr).decode("utf-8", "replace")


def blender_version(exe):
    m = re.search(r"Blender (\d+)\.(\d+)(?:\.(\d+))?", run([exe, "--version"], 60)[1])
    return tuple(int(x or 0) for x in m.groups()) if m else None


def find_blenders():
    """Liste [(version, chemin)], la plus recente en premier."""
    paths = []
    if IS_WIN:
        for var in ("ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(var)
            if base:
                paths += glob.glob(os.path.join(base, "Blender Foundation", "*", "blender.exe"))
                paths.append(os.path.join(base, "Steam", "steamapps", "common", "Blender", "blender.exe"))
    elif IS_MAC:
        for base in ("/Applications", str(Path.home() / "Applications")):
            paths += glob.glob(base + "/Blender*.app/Contents/MacOS/Blender")
    else:
        paths += glob.glob("/opt/blender*/blender") + ["/snap/bin/blender"]
    paths.append(shutil.which("blender") or "")
    found, seen = [], set()
    for p in paths:
        if p and os.path.isfile(p) and os.path.realpath(p) not in seen:
            seen.add(os.path.realpath(p))
            found.append((blender_version(p) or (0, 0, 0), p))
    return sorted(found, reverse=True)


def is_running():
    """Vrai si la fenetre Blender est ouverte (sans confondre avec le serveur blender-mcp)."""
    if IS_WIN:
        return "blender.exe" in run(["tasklist", "/FI", "IMAGENAME eq blender.exe", "/NH"])[1].lower()
    return run(["pgrep", "-x", "Blender" if IS_MAC else "blender"])[0] == 0


def ask_blender(code, timeout=15):
    """Execute du code dans le Blender ouvert, via l'extension MCP. Leve OSError si injoignable."""
    with socket.create_connection((HOST, PORT), timeout=5) as s:
        s.settimeout(timeout)
        s.sendall(json.dumps({"type": "execute", "code": code, "strict_json": True}).encode() + b"\0")
        buf = b""
        while b"\0" not in buf:
            chunk = s.recv(65536)
            if not chunk:
                raise OSError("connexion fermee sans reponse")
            buf += chunk
    return json.loads(buf.split(b"\0")[0])


def desktop_connector():
    """Dossier du connecteur Blender de l'application Claude, ou None."""
    local, roaming, home = os.environ.get("LOCALAPPDATA", ""), os.environ.get("APPDATA", ""), str(Path.home())
    roots = [
        os.path.join(local, "Claude-Data", "*"),
        os.path.join(roaming, "Claude"),
        os.path.join(local, "Packages", "Claude_*", "LocalCache", "Roaming", "Claude"),
        os.path.join(home, "Library", "Application Support", "Claude"),
    ]
    for r in roots:
        for hit in glob.glob(os.path.join(r, "Claude Extensions", "*blender*")):
            if os.path.isfile(os.path.join(hit, "manifest.json")):
                return hit
    return None


def cli_server():
    """Nom d'un serveur Blender declare dans ~/.claude.json, ou None."""
    try:
        servers = json.loads((Path.home() / ".claude.json").read_text(encoding="utf-8")).get("mcpServers", {})
    except (OSError, ValueError):
        return None
    return next((n for n, v in servers.items() if "blender" in (n + json.dumps(v)).lower()), None)
