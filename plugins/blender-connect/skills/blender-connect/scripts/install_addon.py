"""Installe et active l'extension MCP officielle (Blender Lab) dans Blender, sans aucun clic.

Blender doit etre FERME : en quittant, un Blender ouvert reecrit ses preferences et annulerait l'installation.

  python install_addon.py                     # Blender le plus recent
  python install_addon.py --blender <chemin>  # choisir l'executable
  python install_addon.py --file <mcp.zip>    # installer depuis un fichier deja telecharge
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blender_info as b

# Autorise l'acces en ligne (l'extension l'exige) et reactive MCP s'il est deja installe mais decoche.
PREPARE = """
import bpy, addon_utils
p = bpy.context.preferences
p.system.use_online_access = True
for m in addon_utils.modules():
    if m.__name__.startswith('bl_ext.') and m.__name__.endswith('.mcp') and m.__name__ not in p.addons:
        bpy.ops.preferences.addon_enable(module=m.__name__)
bpy.ops.wm.save_userpref()
"""
VERIFY = """
import bpy
p = bpy.context.preferences
on = any(a.module.startswith('bl_ext.') and a.module.endswith('.mcp') for a in p.addons)
print('VERIF', on, p.system.use_online_access)
"""


def step(label, args, must_succeed=True):
    print(f"- {label}...")
    code, out = b.run(args, 300)
    out = "\n".join(x for x in out.splitlines() if x.strip() and not x.startswith("PROGRESS"))
    if must_succeed and code != 0:
        sys.exit(f"ECHEC : {label}\n{out[-2000:]}")
    return out


def python_in(exe, code):
    return [exe, "--background", "--python-exit-code", "1", "--python-expr", code]


def is_ready(exe):
    return "VERIF True True" in step("Verification", python_in(exe, VERIFY))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blender", help="Chemin de l'executable Blender")
    ap.add_argument("--file", help="Fichier .zip de l'extension, deja telecharge")
    ap.add_argument("--repo-url", default=b.REPO_URL, help=argparse.SUPPRESS)  # pour les tests
    a = ap.parse_args()

    if b.is_running():
        sys.exit("Blender est ouvert : enregistrer le travail, fermer Blender, puis relancer ce script.")

    if a.blender:
        exe, version = a.blender, b.blender_version(a.blender)
    else:
        found = b.find_blenders()
        version, exe = found[0] if found else (None, None)
    if not exe or not version:
        sys.exit("Blender introuvable : indiquer son chemin avec --blender.")
    if version[:2] < b.MIN_VERSION:
        sys.exit(f"Blender {version[0]}.{version[1]} est trop ancien : il faut 5.1 ou plus recent.")
    print(f"Blender {'.'.join(map(str, version))} : {exe}")

    ext = [exe, "--online-mode", "--command", "extension"]
    step("Autorisation de l'acces en ligne", python_in(exe, PREPARE))
    if is_ready(exe):
        print("OK : l'extension MCP etait deja installee, elle est active. Ouvrir Blender.")
        return
    # Un autre depot en panne peut faire echouer la commande : seule la verification finale compte.
    if a.file:
        out = step("Installation depuis le fichier", ext + ["install-file", "-r", "user_default", "--enable", Path(a.file).resolve()], False)
    else:
        # Le depot peut deja exister, y compris sous un autre identifiant : on compare l'adresse.
        if f'url: "{a.repo_url}"' not in step("Lecture des depots", ext + ["repo-list"]):
            step("Ajout du depot officiel Blender Lab", ext + ["repo-add", "--name", "lab.blender.org", "--url", a.repo_url, b.REPO_ID])
        out = step("Telechargement et activation de MCP", ext + ["install", "--sync", "--enable", "mcp"], False)
    if not is_ready(exe):
        sys.exit(f"ECHEC : extension non activee.\n{out[-2000:]}")
    print("OK : extension MCP installee et activee. Ouvrir Blender : le serveur demarre tout seul en 1 a 2 secondes.")


if __name__ == "__main__":
    main()
