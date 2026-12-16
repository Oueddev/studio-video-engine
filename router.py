#!/usr/bin/env python3
"""Chef d'orchestre : lit une demande, choisit le moteur, execute la chaine."""
import argparse, json, os, re, subprocess, sys, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
REGISTRE = json.load(open(os.path.join(ICI, "models.json"), encoding="utf-8"))
MOTEURS = {e["id"]: e for e in REGISTRE["engines"]}

SYSTEME = """Tu es le repartiteur d'un studio video. On te donne une demande en francais.
Reponds uniquement en JSON avec les cles :
- tache : texte_vers_video | avatar_parlant | photo_qui_parle | synchronisation_bouche
- chaine : liste d'identifiants de moteurs, dans l'ordre d'execution
- prompt : la demande reecrite en anglais, style cinematographique, 60 mots maximum
- duree_s : duree visee en secondes (entier)
- texte_voix : si quelqu'un parle, le texte exact a prononcer en francais, sinon chaine vide
Choisis parmi ces moteurs uniquement : %s.
N'invente rien sur le contenu : garde les noms, lieux et produits cites.
""" % ", ".join(sorted(MOTEURS))

def plan_par_ia(demande):
    cle = os.environ.get("OPENROUTER_API_KEY")
    if not cle:
        return None
    corps = json.dumps({
        "model": os.environ.get("ROUTER_MODEL", "google/gemini-2.5-flash"),
        "messages": [{"role": "system", "content": SYSTEME},
                     {"role": "user", "content": demande}],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
    }).encode()
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions", data=corps,
        headers={"authorization": "Bearer " + cle, "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = json.loads(r.read())["choices"][0]["message"]["content"]
        return json.loads(txt)
    except Exception as e:
        print("routeur IA indisponible :", e, file=sys.stderr)
        return None

def plan_par_regles(demande):
    d = demande.lower()
    parle = any(m in d for m in ["parle", "dialogue", "dit ", "presente", "explique", "voix", "temoigne"])
    photo = any(m in d for m in ["photo", "portrait", "image fixe"])
    if parle and photo:
        return {"tache": "photo_qui_parle", "chaine": REGISTRE["chaines"]["photo_qui_parle"],
                "prompt": demande, "duree_s": 8, "texte_voix": demande}
    if parle:
        return {"tache": "avatar_parlant", "chaine": REGISTRE["chaines"]["personne_qui_parle_petit_gpu"],
                "prompt": demande, "duree_s": 8, "texte_voix": demande}
    return {"tache": "texte_vers_video", "chaine": REGISTRE["chaines"]["clip_muet"],
            "prompt": demande, "duree_s": 5, "texte_voix": ""}

def executer(plan, dossier):
    os.makedirs(dossier, exist_ok=True)
    fichiers = {"prompt": plan["prompt"], "texte": plan.get("texte_voix", ""),
                "frames": str(int(plan.get("duree_s", 5) * 16)), "voix": "fr-femme"}
    resultat = []
    for i, mid in enumerate(plan["chaine"]):
        m = MOTEURS.get(mid)
        if not m:
            print("moteur inconnu, ignore :", mid, file=sys.stderr); continue
        sortie = os.path.join(dossier, "%02d-%s.mp4" % (i, mid))
        fichiers.update({"sortie": sortie, "dossier": dossier,
                         "audio": fichiers.get("sortie", ""), "video": fichiers.get("sortie", ""),
                         "image": fichiers.get("image", "entree.jpg")})
        cmd = m["commande"].format(**fichiers)
        print("[%d/%d] %s : %s" % (i + 1, len(plan["chaine"]), m["nom"], cmd))
        code = subprocess.call(cmd, shell=True)
        if code != 0:
            print("echec de", m["nom"], "- arret", file=sys.stderr)
            return {"ok": False, "moteur": mid, "fichiers": resultat}
        resultat.append(sortie); fichiers["sortie"] = sortie
    return {"ok": True, "fichiers": resultat}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--demande", required=True)
    p.add_argument("--dossier", default="./sorties")
    p.add_argument("--plan-seulement", action="store_true")
    a = p.parse_args()
    plan = plan_par_ia(a.demande) or plan_par_regles(a.demande)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    if a.plan_seulement:
        return
    print(json.dumps(executer(plan, a.dossier), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
