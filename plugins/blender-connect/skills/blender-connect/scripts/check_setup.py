"""Diagnostic de la connexion Claude <-> Blender. Ne modifie rien."""
import glob
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_info as b

OK, KO, WARN = "[OK]", "[--]", "[!!]"


def addon_folders():
    if os.environ.get("BLENDER_USER_RESOURCES"):
        roots = [os.environ["BLENDER_USER_RESOURCES"]]
    elif b.IS_WIN:
        roots = [os.path.join(os.environ.get("APPDATA", ""), "Blender Foundation", "Blender", "*")]
    elif b.IS_MAC:
        roots = [str(Path.home() / "Library/Application Support/Blender/*")]
    else:
        roots = [str(Path.home() / ".config/blender/*")]
    return [p for r in roots for p in glob.glob(os.path.join(r, "extensions", "*", "mcp", "blender_manifest.toml"))]


def main():
    print(f"Systeme : {b.SYSTEM}")
    todo = []

    found = b.find_blenders()
    for v, p in found:
        good = v[:2] >= b.MIN_VERSION
        print(f"{OK if good else WARN} Blender {'.'.join(map(str, v))}{'' if good else ' (trop ancien, il faut 5.1 ou plus)'} : {p}")
    if not any(v[:2] >= b.MIN_VERSION for v, _ in found):
        print(f"{KO} Aucun Blender 5.1 ou plus recent trouve aux emplacements habituels")
        todo.append("etape 1 (installer ou mettre a jour Blender)")

    conn, cli = b.desktop_connector(), b.cli_server()
    print(f"{OK if conn else KO} Connecteur Blender de l'application Claude : {'installe' if conn else 'absent'}")
    print(f"{OK if cli else KO} Serveur Blender dans ~/.claude.json : {cli or 'absent'}")
    if not (conn or cli):
        todo.append("etape 2 (cote Claude)")
    else:
        print("     (un seul des deux suffit)")

    addons = addon_folders()
    print(f"{OK if addons else KO} Extension MCP dans Blender : {'installee' if addons else 'absente'}")
    for a in addons:
        print(f"     {os.path.dirname(a)}")
    if not addons:
        todo.append("etape 3 (extension dans Blender)")

    running = b.is_running()
    print(f"{OK if running else KO} Blender est {'ouvert' if running else 'ferme'}")
    try:
        r = b.ask_blender("import bpy\nresult = {'v': bpy.app.version_string, 'n': len(bpy.data.objects)}")
        if r.get("status") != "ok":
            raise OSError(str(r)[:200])
        print(f"{OK} Blender repond sur {b.HOST}:{b.PORT} : version {r['result']['v']}, {r['result']['n']} objet(s)")
    except (OSError, ValueError, KeyError) as ex:
        print(f"{KO} Blender ne repond pas sur {b.HOST}:{b.PORT} ({ex})")
        if addons:
            todo.append("etape 4 (ouvrir Blender, demarrer le serveur)")

    print("\nA FAIRE : " + (" ; ".join(todo) if todo else "rien, passer au test final (etape 5)"))


if __name__ == "__main__":
    main()
