#!/usr/bin/env python3
"""Génère le site (HTML statique) dans site/_build à partir de site/content et du code du dépôt.

Usage : python site/build.py          (depuis la racine du dépôt)
Dépendances : pip install markdown pygments
"""
import urllib.parse, unicodedata, json, re, shutil, html, pathlib, datetime, subprocess, zipfile
import markdown
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figures
from markdown.extensions.toc import slugify_unicode
from pygments.formatters import HtmlFormatter

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cours as CM
SITE = ROOT / "site"
CONTENT = SITE / "content"
OUT = SITE / "_build"
GITHUB = "https://github.com/nverstaevel/M2IPMAgenticAI_Student"
SITE_URL = "https://nverstaevel.github.io/M2IPMAgenticAI_Student/"

TDS = {
    "td1": ("TD1", "Application Spring Boot classique", "td1-clinique", "TD1-clinique.md", "La clinique, sans IA"),
    "td2": ("TD2", "Un chat qui interroge l'application", "td2-chat", "TD2-chat.md", "Le Dr Gribouille et ses outils internes"),
    "td3": ("TD3", "Outils externes et contexte", "td3-outils-externes", "TD3-outils-externes.md", "Des outils externes et un tableau de mesures"),
    "td4": ("TD4", "Agent ReAct", "td4-agent-react", "TD4-agent-react.md", "Une boucle d'agent et ses traces commentées"),
    "td5": ("TD5", "Agents à rôles", "td5-agents-roles", "TD5-agents-roles.md", "Un duo vétérinaire / gardien et un dossier PDF"),
    "td6": ("TD6", "Le jeu de la clinique en MCP", "td6-mcp-jeu", "TD6-jeu-mcp.md", "Des architectures d'agents comparées par leurs scores"),
}
SEANCES = ["cm1", "td1", "td2", "cm2", "td3", "td4", "td5", "cm3", "td6"]   # résumés des CM : cours.py ; des TD : TDS
ZIP_COMPLET = GITHUB + "/archive/refs/heads/main.zip"

def esc(s): return html.escape(s, quote=True)

def md_render(text, toc=True):
    exts = ["tables", "fenced_code", "sane_lists", "attr_list", "md_in_html", "codehilite", "toc"]
    cfg = {"codehilite": {"guess_lang": False, "css_class": "codehilite"},
           "toc": {"slugify": slugify_unicode, "permalink": "#", "permalink_title": "Lien vers cette section", "toc_depth": "2-3"}}
    text = re.sub(r"^Q: (.*)\n^R: (.*)$", lambda mm: '<details class="qa" markdown="1"><summary>' + mm.group(1) + '</summary>\n\n' + mm.group(2) + '\n\n</details>\n', text, flags=re.M)
    text = re.sub(r"((?:^- .*\n)+)\{: \.(plus|moins) \}", lambda mm: '<div class="' + mm.group(2) + '" markdown="1">\n<p class="lbl">' + ("Avantages" if mm.group(2) == "plus" else "Limites") + '</p>\n\n' + mm.group(1) + '\n</div>\n', text, flags=re.M)
    m = markdown.Markdown(extensions=exts, extension_configs=cfg)
    h = m.convert(text)
    h = re.sub(r"<p>\{\{fig:(\w+)\}\}</p>", lambda mm: figures.render(mm.group(1)), h)
    return h, getattr(m, "toc_tokens", [])

def inline(text):
    h = markdown.markdown(text, extensions=["sane_lists"])
    return re.sub(r"^<p>(.*)</p>$", r"\1", h.strip(), flags=re.S)

def front(path):
    t = path.read_text(encoding="utf-8")
    meta = {}
    if t.startswith("---"):
        _, fm, body = t.split("---", 2)
        for ligne in fm.strip().splitlines():
            k, _, v = ligne.partition(":"); meta[k.strip()] = v.strip()
        t = body
    return meta, t.strip()

def lst(v): return [x.strip() for x in v.split(",") if x.strip()]

# ----------------------------------------------------------------------------- contenu
NOTIONS, RECETTES = {}, {}
for p in sorted((CONTENT / "notions").glob("*.md")):
    meta, body = front(p); meta["id"] = p.stem; meta["body"] = body; NOTIONS[p.stem] = meta
for p in sorted((CONTENT / "recettes").glob("*.md")):
    meta, body = front(p); meta["id"] = p.stem; meta["body"] = body; RECETTES[p.stem] = meta
PATTERNS = {}
for p in sorted((CONTENT / "patterns").glob("*.md")):
    meta, body = front(p); meta["id"] = p.stem; meta["body"] = body; PATTERNS[p.stem] = meta
AIDES = json.loads((CONTENT / "aides.json").read_text(encoding="utf-8"))

# références croisées : où une notion / recette est utilisée
USAGE_N, USAGE_R = {k: [] for k in NOTIONS}, {k: [] for k in RECETTES}
for td, steps in AIDES.items():
    for step, a in steps.items():
        for n in a.get("notions", []): USAGE_N[n].append((td, step))
        for r in a.get("recettes", []): USAGE_R[r].append((td, step))
RECETTES_PAR_NOTION = {k: [] for k in NOTIONS}
for rid, r in RECETTES.items():
    for n in lst(r.get("notions", "")): RECETTES_PAR_NOTION.setdefault(n, []).append(rid)

SEARCH = []
def add_search(titre, url, texte, genre):
    texte = re.sub(r"```.*?```", " ", texte, flags=re.S)
    texte = re.sub(r"[#>*`|\[\]()]+", " ", texte)
    SEARCH.append({"t": titre, "u": url, "g": genre, "x": re.sub(r"\s+", " ", texte)[:1500]})

# ----------------------------------------------------------------------------- code : cartes des TODO
def construire_zips():
    """Une archive par TD, faite des seuls fichiers suivis par Git (ni target/, ni clé, ni réglage personnel)."""
    dest = OUT / "zip"; dest.mkdir(parents=True, exist_ok=True)
    tailles = {}
    for td, (_, _, dossier, _, _) in TDS.items():
        dossiers = [dossier] + (["jeu-bestiaire"] if td == "td6" else [])
        fichiers = subprocess.run(["git", "ls-files", "-z", "--", *dossiers], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\0")
        cible = dest / f"{dossier}.zip"
        with zipfile.ZipFile(cible, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(x for x in fichiers if x and (ROOT / x).exists()):
                z.write(ROOT / f, f)
        assert f"{dossier}/pom.xml" in zipfile.ZipFile(cible).namelist(), f"archive incomplète : {cible}"
        tailles[td] = max(1, round(cible.stat().st_size / 1024))
    return tailles

ZIPS = {}
def lien_zip(td, root=""):
    dossier = TDS[td][2]
    avec = " avec le jeu" if td == "td6" else ""
    return f'<a class="btn ghost" href="{root}zip/{dossier}.zip" download>Télécharger en ZIP{avec} ({ZIPS[td]} Ko)</a>'

def scan_todos():
    res = {k: [] for k in TDS}
    for td, (_, _, dossier, _, _) in TDS.items():
        base = ROOT / dossier
        for f in sorted(base.rglob("*.java")):
            for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if "TODO TD" in l:
                    txt = re.sub(r"^\W*(//|/\*+|\*)?\s*TODO\s*TD\d\s*(\([^)]*\))?\s*:?\s*", "", l.strip()).rstrip("*/ ").strip()
                    ctx = re.search(r"\(([^)]*)\)", l)
                    res[td].append({"fichier": str(f.relative_to(ROOT)), "ligne": i, "texte": txt or "à écrire",
                                    "etape": ctx.group(1) if ctx and "étape" in ctx.group(1) else ""})
    return res
TODOS = scan_todos()

# ----------------------------------------------------------------------------- gabarit
GROUPES = {
    "comprendre": ("Comprendre", [("notions/index.html", "Notions", "Une idée du cours, un schéma, un auto-test"),
                                  ("architectures/index.html", "Architectures", "Les montages d'agents, et quand les choisir"),
                                  ("cours/index.html", "Cours", "Les diapositives des trois CM")]),
    "faire": ("Faire", [("recettes/index.html", "Recettes", "Le geste technique, pas à pas"),
                        ("code.html", "Code", "Les dossiers de départ, sur GitHub ou en ZIP"),
                        ("outils.html", "Outils", "Les pages qui montrent ce que fait un agent")]),
    "aide": ("Aide", [("depannage.html", "Dépannage", "Retrouver une erreur par son symptôme"),
                      ("preparation.html", "Préparer son ordinateur", "Java, Maven, Git et un modèle, Windows ou Mac"),
                      ("commun.html", "Organisation et règles", "Rythme, journal, Git, sécurité"),
                      ("ressources.html", "Ressources", "Les documentations citées, TD par TD"),
                      ("contribuer.html", "Améliorer le cours", "Signaler une erreur, critiquer, proposer")]),
}

def ic(nom):
    d = {"loupe": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.6-4.6"/>', "theme": '<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor"/>',
         "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>', "liste": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>'}[nom]
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'

# Croix de clinique dont le cœur est une flamme
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M11 1h10v10h10v10H21v10H11V21H1V11h10z" fill="#0b6353"/>'
        '<path d="M16.6 7c.6 3.4 5 5.2 5 10a5.6 5.6 0 0 1-11.2 0c0-2.3 1.1-3.6 2-4.8.3 1.3.9 2 1.7 2.3C14 11.800 15 9.200 16.600 7z" fill="#ffc68a"/></svg>')
FAVICON = "data:image/svg+xml," + __import__("urllib.parse", fromlist=["quote"]).quote(LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '))

FORMULAIRES = [("1-erreur.yml", "Signaler une erreur", "Du code qui ne marche pas, une commande qui échoue, un texte faux."),
               ("2-pas-clair.yml", "Dire que ce n'est pas clair", "Une consigne ambiguë, une notion mal expliquée."),
               ("3-critique.yml", "Contester une affirmation", "Vous n'êtes pas d'accord, et vous avez de quoi l'appuyer."),
               ("4-proposition.yml", "Proposer un ajout", "Une panne résolue, un exemple, une ressource, une idée.")]

def lien_issue(modele, rel=None, td=None):
    q = {"template": modele}
    if rel: q["page"] = SITE_URL + ("" if rel == "index.html" else rel)
    if td: q["seance"] = td.upper()
    return esc(f"{GITHUB}/issues/new?" + urllib.parse.urlencode(q))

def bloc_retour(rel, td=None):
    """En bas de chaque page : ouvrir une issue GitHub avec l'adresse déjà remplie (chaque étape de TD a aussi ses propres liens)."""
    m = re.match(r"cours/(cm\d)\.html", rel)
    return ('<aside class="retour" aria-label="Améliorer cette page"><p><strong>Une erreur, un doute, un désaccord ?</strong> Aidez à améliorer cette page sur GitHub.</p><p>'
            + "".join(f'<a data-issue href="{lien_issue(f, rel, td or (m and m.group(1)))}">{esc(n)}</a>' for f, n, _ in FORMULAIRES) + "</p></aside>")

def fil_html(rel, titre, root, fil):
    """Fil d'Ariane : Accueil / groupe ou liste parente / page."""
    if fil is None:
        fil = []
        if rel.count("/") and not rel.endswith("index.html"):
            parent = rel.split("/")[0] + "/index.html"
            nom = next((n for _, (_, ps) in GROUPES.items() for h, n, _d in ps if h == parent), None)
            if nom: fil = [(parent, nom)]
    items = [("index.html", "Accueil")] + fil
    return ('<nav class="fil" aria-label="Fil d\'Ariane">' + "".join(f'<a href="{root}{h}">{esc(n)}</a>' for h, n in items) + f'<span aria-current="page">{esc(titre)}</span></nav>')

def typo(h):
    """Espaces insécables devant ? ! : ; » % et après « , hors code, scripts et attributs."""
    out, saute = [], 0
    for m in re.split(r"(<[^>]+>)", h):
        if m.startswith("<"):
            b = re.match(r"<(/?)(pre|code|script|style|template|svg)\b", m)
            if b: saute += -1 if b.group(1) else 1
        elif not saute: m = re.sub(r" (?=[?!:;»%])", "\u00a0", m).replace("« ", "«\u00a0")
        out.append(m)
    return "".join(out)

def page(rel, titre, corps, side="", extra_head="", td_ctx=None, fil=None, hero="", large=False, root=None):
    if root is None: root = "../" * rel.count("/")
    cour = lambda h: ' aria-current="page"' if h == rel else ""
    sea = ""
    for s in SEANCES:
        if s in TDS: sea += f'<a class="sea" href="{root}td/{s}.html"{cour(f"td/{s}.html")}><b>{TDS[s][0]}</b><span>{esc(TDS[s][1])}</span></a>'
        else: sea += f'<a class="sea cm" href="{root}cours/{s}.html"{cour(f"cours/{s}.html")}><b>{CM.CMS[s][0]}</b><span>{esc(CM.CMS[s][3])}</span></a>'
    nav = f'<details class="menu{" ici" if rel.startswith("td/") else ""}"><summary>Séances</summary><div>{sea}</div></details>'
    for g, (nom, ps) in GROUPES.items():
        ici = any(h == rel or ("/" in h and rel.startswith(h.split("/")[0] + "/")) for h, _, _ in ps)
        nav += (f'<details class="menu{" ici" if ici else ""}"><summary>{nom}</summary><div>'
                + "".join(f'<a href="{root}{h}"{cour(h)}>{esc(n)}<small>{esc(d)}</small></a>' for h, n, d in ps) + "</div></details>")
    corps, side = typo(corps), typo(side)
    corps = corps.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    haut = "" if hero else f'<div class="haut-page">{fil_html(rel, titre, root, fil)}</div>'
    base = f'<base href="{SITE_URL}">' if root == SITE_URL else ""
    doc = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{base}
<title>{esc(titre)} | IA agentiques avec Spring AI</title>
<meta name="description" content="Sujets, notions, recettes et dépannage pour les TD « IA agentiques avec Spring AI » (M2 MIAGE IPM, Université Toulouse Capitole)">
<script>(function(){{var d=document.documentElement,t=null;d.classList.add('js');try{{t=localStorage.getItem('m2ipm:theme')}}catch(e){{}}d.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}})()</script>
<link rel="icon" href="{FAVICON}"><link rel="preload" href="{root}assets/fonts/texte.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{root}assets/fonts/titres.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css"><link rel="stylesheet" href="{root}assets/pygments.css">{extra_head}
</head><body data-root="{root}"{f' data-td="{td_ctx}"' if td_ctx else ''}>
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="top"><a class="brand" href="{root}index.html">{LOGO}<span>Clinique des créatures</span></a>
<nav aria-label="Navigation principale">{nav}</nav>
<div class="tools"><button id="btn-search" type="button" aria-label="Rechercher">{ic("loupe")}<span>Rechercher</span><kbd>/</kbd></button><button id="btn-theme" type="button" aria-label="Passer du thème clair au thème sombre" title="Thème clair ou sombre">{ic("theme")}</button><button id="btn-menu" type="button" aria-expanded="false" aria-label="Menu">{ic("menu")}</button></div></header>
<dialog id="search" aria-label="Rechercher dans le site"><form method="dialog"><input id="q" type="search" placeholder="Un mot, un message d'erreur, une classe…" autocomplete="off" aria-label="Rechercher"><button type="submit" value="ok" class="sr" tabindex="-1">Ouvrir</button><button type="submit" value="fermer">Fermer</button></form><ul id="res"></ul><p class="hint"><span id="nres" role="status"></span>Flèches pour choisir, Entrée pour ouvrir.</p></dialog>
{hero}<div class="layout{' with-side' if side else ''}">{f'<aside class="side" id="somm">{side}</aside><button id="btn-somm" type="button" aria-expanded="false" aria-controls="somm">{ic("liste")}<span>Sommaire</span></button>' if side else ''}<main id="contenu"{' class="large"' if large else ''}>{haut}{corps}{bloc_retour(rel, td_ctx) if rel not in ("404.html", "contribuer.html") else ""}</main></div>
<footer><div><span>IA agentiques avec Spring AI, M2 MIAGE IPM, Université Toulouse Capitole</span><a href="{GITHUB}">Dépôt étudiant</a><a href="{root}credits.html">Crédits et usage de l'IA</a><span>Version du {datetime.date.today().strftime('%d/%m/%Y')}</span><span>Statistiques de visite anonymes (GoatCounter), sans cookie ni donnée personnelle.</span></div></footer>
<script data-goatcounter="https://nverstae.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
<script src="{root}assets/site.js" defer></script></body></html>"""
    p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(doc, encoding="utf-8")

def chips(ids, kind, root):
    base = {"n": "notions", "r": "recettes"}[kind]; src = NOTIONS if kind == "n" else RECETTES
    return "".join(f'<a class="chip {kind}" href="{root}{base}/{i}.html">{esc(src[i]["title"])}</a>' for i in ids if i in src)

def propre(s): return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def toc_html(tokens, durees=None, td=None, profond=True):
    """Sommaire de la page. Pour un TD, les étapes portent leur numéro, leur durée et leur état."""
    def lien(x):
        nom = propre(x["name"]); m = re.match(r"Étape (\d+) — (.*)", nom)
        if td and m:
            n, court = m.groups()
            return (f'<a class="et" href="#{x["id"]}" data-k="{td}-s{n}" data-court="Étape {n}"><i>{n}</i><span>{esc(court)}<span class="sr"></span></span>'
                    f'<small>{esc("".join(re.findall(r"^[0-9h ]+(?:min)?", (durees or {}).get(n, ""))))}</small></a>')
        return f'<a href="#{x["id"]}">{esc(nom)}</a>'
    out = ["<nav class='toc' aria-label='Sommaire'><p>Sur cette page</p><ul>"]
    for x in tokens:
        out.append("<li>" + lien(x))
        if profond and x.get("children"): out.append("<ul>" + "".join(f"<li>{lien(c)}</li>" for c in x["children"]) + "</ul>")
        out.append("</li>")
    return "".join(out) + "</ul></nav>"

def index_sections(h, url, titre_page, genre):
    """Une entrée de recherche par section, pour arriver au bon endroit et pas en haut de la page."""
    for ch in re.split(r'(?=<h[23] id=)', h)[1:]:
        m = re.match(r'<h[23] id="([^"]+)">(.*?)<a class="headerlink".*?</h[23]>', ch, flags=re.S)
        if not m: continue
        x = re.sub(r"\s+", " ", propre(re.sub(r"<(/?)(p|li|td|th|tr|pre|div|h\d)[^>]*>", r" \g<0>", ch[m.end():])))
        SEARCH.append({"t": propre(m.group(2)), "p": titre_page, "u": f"{url}#{m.group(1)}", "g": genre, "x": x[:1100]})

# ----------------------------------------------------------------------------- pages TD
def step_key(titre):
    m = re.match(r"Étape (\d+)", titre)
    if m: return m.group(1)
    if titre.startswith("Avant la séance — "): return "avant"
    return None

FICHES = None
SANS_LIEN = set()
ALIAS = {   # titre court employé dans les sujets -> fiche
    "API REST et validation": "notions/api-rest-validation.html", "Appel d'outils": "notions/appel-outils.html", "Arrêts de l'agent": "notions/arrets-agent.html",
    "Comparer des prompts": "recettes/comparer-prompts.html", "Mesurer les tokens": "recettes/mesurer-tokens.html", "Profils de lancement": "recettes/profils-lancement.html",
    "Scénarios en Markdown": "notions/scenarios-md.html", "Tester avec le modèle simulé": "recettes/tester-avec-modele-simule.html", "Vérifier le modèle": "recettes/verifier-modele.html",
    "Écrire un prompt système": "recettes/ecrire-prompt-systeme.html", "Évaluer un agent": "notions/evaluer-agent.html"}
def lier_fiches(h, root):
    """« Notion : *Couches Spring* » : le titre en italique devient un lien vers la fiche."""
    global FICHES
    if FICHES is None:
        FICHES = [(CM.norm(f["title"]), f"{d}/{i}.html") for d, src in (("notions", NOTIONS), ("recettes", RECETTES), ("architectures", PATTERNS)) for i, f in src.items()]
    def lien(m):
        n = CM.norm(m.group(1)); ident = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", m.group(1).lower()).encode("ascii", "ignore").decode()).strip("-")
        exact = next((u for _, u in FICHES if u.split("/")[1] == ident + ".html"), None)
        exact = exact or ALIAS.get(html.unescape(m.group(1)).replace("’", "'"))
        if exact: return f'<a href="{root}{exact}">{m.group(1)}</a>'
        hit = next((u for k, u in FICHES if k == n), None) or (next((u for k, u in FICHES if len(n) > 7 and k.startswith(n)), None))
        if not hit: SANS_LIEN.add(m.group(1))
        return f'<a href="{root}{hit}">{m.group(1)}</a>' if hit else m.group(0)
    return re.sub(r"<p>(?:(?!</p>).)*?(?:Notion|Recette|Architecture)s? :.*?</p>", lambda p: re.sub(r"<em>([^<]+)</em>", lien, p.group(0)), h, flags=re.S)

def qui_fait(h):
    """Les pictogrammes des sujets deviennent des étiquettes lisibles : « À vous », « Fourni »."""
    h = re.sub(r"(<li>\s*(?:<p>)?)🧠\s*", r'\1<span class="qui v">À vous</span>', h)
    h = re.sub(r"(<li>\s*(?:<p>)?)🧰\s*", r'\1<span class="qui f">Fourni</span>', h)
    h = re.sub(r"🧠 (à vous)", r'<span class="nb"><span class="pt v" aria-hidden="true"></span>\1</span>', h)
    h = re.sub(r"🧰 (\w+)", r'<span class="nb"><span class="pt f" aria-hidden="true"></span>\1</span>', h)
    return h.replace("🧠 ", '<span class="pt v" aria-hidden="true"></span>').replace("🧰 ", '<span class="pt f" aria-hidden="true"></span>')

def build_td(td):
    num, theme, dossier, fichier, livrable = TDS[td]
    meta_txt = (CONTENT / "sujets" / fichier).read_text(encoding="utf-8")
    body_md = re.sub(r"^# .*\n", "", meta_txt, count=1)
    body_md = body_md.replace("## Avant la séance", "**Où vous allez coder**\n\n{{fig:carte_" + td + "}}\n\n## Avant la séance", 1)
    h, tokens = md_render(body_md)
    brut = h
    root = "../"
    # cases à cocher
    n_chk = [0]
    def chk(m):
        n_chk[0] += 1
        return f'<li class="task"><label><input type="checkbox" data-k="{td}-c{n_chk[0]}"> {m.group(1)}</label></li>'
    h = re.sub(r"<li>\[ \] (.*?)</li>", chk, h, flags=re.S)
    h = lier_fiches(qui_fait(h), root)
    durees = {n: d.strip() for n, d in re.findall(r"^\| (\d+)\. [^|]+ \| ([^|]+) \|", body_md, flags=re.M)}
    ids_etapes = {}
    # une <section> par partie ; dans une étape : énoncé, puis aide, puis point de contrôle
    morceaux = re.split(r"(?=<h[23] id=)", h)
    out, n_steps = [], 0
    for ch in morceaux:
        m = re.match(r"<h([23]) id=\"([^\"]+)\">(.*?)(<a class=\"headerlink\".*?</a>)</h[23]>", ch, flags=re.S)
        if not m: out.append(ch); continue
        niv, hid, titre_h, perma = m.groups(); reste = ch[m.end():]
        k = step_key(propre(titre_h)) if niv == "3" else None
        a = AIDES.get(td, {}).get(k) if k else None
        num_e = re.match(r"Étape (\d+) — (.*)", titre_h, flags=re.S)
        if num_e:
            ids_etapes[num_e.group(1)] = hid
            tete = (f'<h3 id="{hid}" data-court="Étape {num_e.group(1)}"><span class="no">{num_e.group(1)}<span class="sr"> : </span></span><span>{num_e.group(2)}</span>'
                    f'<span class="du">{esc(durees.get(num_e.group(1), ""))}</span></h3>')
            reste = re.sub(r"<p><strong>Objectif\.</strong>", '<p class="objectif"><strong>Objectif.</strong>', reste, count=1)
        else: tete = m.group(0)
        if a:
            n_steps += 1
            ind = "".join(f'<details class="indice"><summary>Indice {q}</summary><div>{inline(x)}</div></details>' for q, x in enumerate(a.get("indices", []), 1))
            bloc = ('<div class="aide"><p class="aide-t">Bloqué ? Ouvrez un indice, un seul à la fois.</p>' + ind
                    + (f'<p class="aide-l"><span>Comprendre</span>{chips(a.get("notions", []), "n", root)}</p>' if a.get("notions") else "")
                    + (f'<p class="aide-l"><span>Faire</span>{chips(a.get("recettes", []), "r", root)}</p>' if a.get("recettes") else "") + "</div>")
            valider = (f'<label class="valider"><input type="checkbox" data-k="{td}-s{k}"> J\'ai validé ce point de contrôle</label>'
                       f'<p class="souci">Un problème dans cette étape ? <a href="{lien_issue("1-erreur.yml", f"td/{td}.html#{hid}", td)}">Signaler une erreur</a> <a href="{lien_issue("2-pas-clair.yml", f"td/{td}.html#{hid}", td)}">Dire que ce n\'est pas clair</a></p>')
            i_c = reste.find("<p><strong>Point de contrôle")
            if i_c >= 0:
                fin = reste.find("<blockquote>", i_c); fin = fin if fin >= 0 else len(reste)
                reste = reste[:i_c] + bloc + f'<div class="controle">{reste[i_c:fin]}{valider}</div>' + reste[fin:]
            else: reste += bloc + f'<div class="controle">{valider}</div>'
        out.append(f'<section class="partie{" etape" if num_e else ""}">{tete}{reste}</section>')
    h = "".join(out)
    # le tableau « Parcours guidé » mène aux étapes
    h = re.sub(r"<td>(\d+)\. ([^<]+)</td>", lambda m: f'<td><a href="#{ids_etapes[m.group(1)]}">{m.group(1)}. {m.group(2)}</a></td>' if m.group(1) in ids_etapes else m.group(0), h)
    total = n_chk[0] + n_steps
    # fiche « dossier de départ »
    todos = TODOS[td]
    par_fichier = {}
    for t in todos: par_fichier.setdefault(t["fichier"], []).append(t)
    def li_fichier(f, ts):
        court = f.split("/src/main/java/fr/m2ipm/clinique/")[-1]
        sous = "".join(
            '<li><a href="%s/blob/main/%s#L%d">l.%d</a> %s</li>' % (GITHUB, f, t["ligne"], t["ligne"], esc(t["texte"][:150]))
            for t in ts)
        return ('<li><a href="%s/blob/main/%s#L%d"><code>%s</code></a> <span class="cnt">%d point%s</span><ul>%s</ul></li>'
                % (GITHUB, f, ts[0]["ligne"], esc(court), len(ts), "s" if len(ts) > 1 else "", sous))
    lignes = "".join(li_fichier(f, ts) for f, ts in par_fichier.items())
    fiche = (f'<section class="depart"><h2 class="nodot">Dossier de départ</h2>'
             f'<p><a class="btn" href="{GITHUB}/tree/main/{dossier}">Ouvrir <code>{dossier}</code> sur GitHub</a> '
             f'<a class="btn ghost" href="{GITHUB}/blob/main/{dossier}/README.md">README du dossier</a> {lien_zip(td, root)}</p>'
             + (f'<details><summary><strong>{len(todos)} marqueurs <code>TODO {num}</code></strong> dans {len(par_fichier)} fichier{"s" if len(par_fichier) > 1 else ""}</summary><ul class="todos">{lignes}</ul>'
                f'<p class="note">Dans Eclipse : vue <em>Tasks</em> ; IntelliJ : fenêtre <em>TODO</em>. Les tests des squelettes échouent tant que les TODO ne sont pas traités : c\'est normal.</p></details>'
                if todos else '<p>Pas de squelette à compléter : vous écrivez votre code dans le dossier.</p>')
             + "</section>")
    prec = list(TDS)[list(TDS).index(td) - 1] if td != "td1" else None
    suiv = list(TDS)[list(TDS).index(td) + 1] if td != "td6" else None
    pager = '<nav class="pager" aria-label="TD précédent et suivant">' + (f'<a href="{prec}.html"><small>{TDS[prec][0]}, le précédent</small>{esc(TDS[prec][1])}</a>' if prec else "<span></span>") \
            + (f'<a href="{suiv}.html"><small>{TDS[suiv][0]}, le suivant</small>{esc(TDS[suiv][1])}</a>' if suiv else "") + "</nav>"
    pats_td = PAT_PAR_TD.get(td, [])
    chips_p = ('<p class="pats">Architectures de ce TD : ' + "".join(f'<a class="chip p" href="../architectures/{q}.html">{esc(PATTERNS[q]["title"])}</a>' for q in pats_td) + '</p>') if pats_td else ''
    head = (f'<header class="td-head"><h1>{num}. {esc(theme)}</h1>'
            f'<p class="livre"><strong>Vous livrez :</strong> {esc(livrable)}. Séance de 3 h, seul ou à deux.</p>'
            f'<div class="progress" data-prefix="{td}-" data-total="{total}"><span class="bar"><i></i></span><span class="pct">0 %</span></div></header>')
    vue = ('<div class="vue"><span id="l-vue">Afficher</span><span class="seg" role="group" aria-labelledby="l-vue"><button type="button" data-v="tout" aria-pressed="true">Tout le sujet</button>'
           '<button type="button" data-v="un" aria-pressed="false">Une partie à la fois</button></span></div>')
    pas = '<div class="pas"><button class="btn ghost" type="button">Précédent</button><button class="btn" type="button">Suivant</button></div>'
    corps = head + fiche + chips_p + vue + f'<article class="sujet">{h}</article>' + pas + pager
    page(f"td/{td}.html", f"{num}. {theme}", corps, side=toc_html(tokens, durees, td), td_ctx=td, fil=[])
    add_search(f"{num}. {theme}", f"td/{td}.html", livrable, "Séance")
    index_sections(brut, f"td/{td}.html", f"{num}. {theme}", "Séance")
    return total

# ----------------------------------------------------------------------------- notions, recettes, patterns
def usage_html(uses, root):
    if not uses: return ""
    items = "".join(f'<li><a href="{root}td/{td}.html">{TDS[td][0]}</a>{" · étape " + s if s.isdigit() else (" · avant la séance" if s == "avant" else "")}</li>' for td, s in uses)
    return f'<ul class="usage">{items}</ul>'

PAT_PAR_NOTION = {k: [] for k in NOTIONS}; PAT_PAR_RECETTE = {k: [] for k in RECETTES}; PAT_PAR_TD = {k: [] for k in TDS}
for pid, p in PATTERNS.items():
    for n in lst(p.get("notions", "")): PAT_PAR_NOTION.setdefault(n, []).append(pid)
    for r in lst(p.get("recettes", "")): PAT_PAR_RECETTE.setdefault(r, []).append(pid)
    for t in lst(p.get("td", "")): PAT_PAR_TD.setdefault(t, []).append(pid)

def reperes(lignes):
    """Bandeau de repères d'une fiche : d'où elle vient, où elle sert."""
    return '<dl class="reperes">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in lignes if b) + "</dl>"

def liens_td(uses, root):
    vus = {}
    for td, s in uses: vus.setdefault(td, []).append(s)
    return "".join(f'<a href="{root}td/{td}.html">{TDS[td][0]}' + (", étape" + ("s " if len(e) > 1 else " ") + " et ".join([", ".join(e[:-1]), e[-1]] if len(e) > 1 else e) if (e := [s for s in ss if s.isdigit()]) else "") + "</a>" for td, ss in vus.items())

def fratrie(parcours, ident, numero, nom):
    """Colonne de gauche des fiches : les voisines de la même famille, puis les autres familles."""
    fid = dict(parcours)[ident].get("famille")
    f = next(x for x in FAM_REC if x[0] == fid)
    return (f'<nav aria-label="{nom} de la même famille"><p>{esc(f[1].split(" :")[0])}</p><ul>'
            + "".join(f'<li><a href="{k}.html"{" aria-current=page" if k == ident else ""}>{esc(x["title"])}</a></li>' for k, x in parcours if x.get("famille") == fid)
            + f'</ul><p>Autres familles</p><ul>' + "".join(f'<li><a href="index.html#{g[0]}">{esc(g[1].split(" :")[0])}</a></li>' for g in FAM_REC if g[0] != fid) + "</ul></nav>")

def pager_fiches(pv, nx):
    return ('<nav class="pager" aria-label="Fiche précédente et suivante">' + (f'<a href="{pv[0]}.html"><small>Fiche précédente</small>{esc(pv[1]["title"])}</a>' if pv else "<span></span>")
            + (f'<a href="{nx[0]}.html"><small>Fiche suivante</small>{esc(nx[1]["title"])}</a>' if nx else "") + "</nav>")

def filtres():
    return ('<div class="filtres" id="filtres"><div role="group" aria-label="Filtrer par TD"><span>TD</span><button type="button" data-f="td" data-v="">Tous</button>'
            + "".join(f'<button type="button" data-f="td" data-v="{x}">{TDS[x][0]}</button>' for x in TDS)
            + '</div><div role="group" aria-label="Filtrer par famille"><span>Famille</span><button type="button" data-f="fam" data-v="">Toutes</button>'
            + "".join(f'<button type="button" data-f="fam" data-v="{f[0]}">{esc(f[1].split(" :")[0])}</button>' for f in FAM_REC) + '</div></div><p id="nb" role="status"></p>')

def rang(ident, f, numero, tds):
    return (f'<a class="rec" href="{ident}.html" data-fam="{f.get("famille")}" data-td="{" ".join(tds)}"><span class="num">{numero}</span><b>{esc(f["title"])}</b>'
            f'<span class="res">{inline(f.get("resume", ""))}</span><span class="ou">{", ".join(TDS[x][0] for x in tds if x in TDS)}</span></a>')

def familles(parcours, intros, numero, tds_de):
    return "".join(f'<section class="famrec" id="{fid}"><h2>{esc(titre)} <small>{quand}</small></h2><p class="intro">{esc(intros[fid])}</p><div class="rangs">'
                   + "".join(rang(k, x, numero(x), tds_de(k, x)) for k, x in parcours if x.get("famille") == fid) + "</div></section>" for fid, titre, _i, quand in FAM_REC)

def liens_recettes(ids, root):
    return '<div class="liens">' + "".join(
        f'<a href="{root}recettes/{r}.html"><b>{esc(RECETTES[r]["title"])}</b><span>{inline(RECETTES[r].get("resume", ""))}</span></a>' for r in ids if r in RECETTES) + "</div>"

def liens_patterns(ids, root):
    return '<div class="liens">' + "".join(
        f'<a href="{root}architectures/{p}.html"><b>{esc(PATTERNS[p]["title"])}</b><span>{inline(PATTERNS[p].get("resume", ""))}</span></a>' for p in ids if p in PATTERNS) + "</div>"

_IDX = None
def lien_slide(texte, root="../"):
    """Un titre de notion « CM1 — Titre » devient un lien vers la diapositive du même titre, s'il existe."""
    global _IDX
    if _IDX is None: _IDX = CM.titre_index()
    hit = CM.trouver(_IDX, texte)
    if hit: return f'<a href="{root}cours/{hit[0]}.html#{hit[1]}">{esc(texte)}</a>'
    m = re.match(r"CM(\d)", texte)
    if m: return f'<a href="{root}cours/cm{m.group(1)}.html">{esc(texte)}</a>'
    return esc(texte)

FAM_REC = [("methode", "Méthode : à garder sous la main", "Les trois gestes qui servent à tous les TD : tenir son journal, tester sans vrai modèle, diagnostiquer une panne.", "dès le TD1"),
           ("spring", "Spring Boot, le socle", "Une application en couches : données, règles métier, API, sécurité. Rien d'IA ici, mais les TD suivants s'appuieront dessus.", "TD1"),
           ("modele", "Parler à un modèle", "Brancher un fournisseur, écrire un prompt, garder une mémoire, obtenir un objet Java.", "TD2"),
           ("outils", "Outils, sources et contexte", "Donner au modèle de quoi lire ou agir, sans lui laisser la main sur les écritures, et mesurer ce que cela coûte.", "TD2 à TD3"),
           ("agents", "Agents", "De la boucle d'agent à plusieurs agents qui se répartissent les rôles, puis au jeu MCP.", "TD4 à TD6")]
FAM_IDX = {f[0]: i for i, f in enumerate(FAM_REC, 1)}

INTRO_NOT = {"methode": "Deux idées qui traversent tous les TD : tester sans vrai modèle, évaluer et comparer des agents.",
             "spring": "Ce que vous savez déjà de Spring Boot, et sur quoi le modèle de langage s'appuiera : couches, données, API, sécurité.",
             "modele": "Comment un modèle reçoit une demande et y répond : configuration, prompt, réglages, mémoire, coût, sortie structurée.",
             "outils": "Comment le modèle lit ou agit sur le monde extérieur, et pourquoi l'humain garde la main sur les écritures.",
             "agents": "La boucle, ses arrêts, ses traces, puis les agents à rôles, les scénarios Markdown et le protocole MCP."}

def num_not(n): return f'{FAM_IDX.get(n.get("famille"), 0)}.{n.get("ordre", "0")}'

def parcours_not():
    return sorted(NOTIONS.items(), key=lambda kv: (FAM_IDX.get(kv[1].get("famille"), 9), int(kv[1].get("ordre", "99") or 99)))

def build_notions():
    PARCN = parcours_not(); POSN = {k: i for i, (k, _) in enumerate(PARCN)}
    tds_de = lambda k, n: sorted({td for td, _ in USAGE_N[k]} | set(lst(n.get("td", ""))))
    for nid, n in NOTIONS.items():
        h, toks = md_render(n["body"])
        rec = RECETTES_PAR_NOTION.get(nid, [])
        if not rec: print("ATTENTION : notion sans recette :", nid)
        cm = "<br>".join(lien_slide(x.strip()).replace(" — ", " : ", 1) for x in re.split(r"\s*;\s*", n.get("cm", "")) if x.strip())
        pats = PAT_PAR_NOTION.get(nid, []); i = POSN[nid]
        corps = (f'<h1>{esc(n["title"])}</h1><p class="lead">{inline(n.get("resume",""))}</p>'
                 + reperes([("Dans le cours", cm), ("Dans les TD", liens_td(USAGE_N[nid], "../"))])
                 + f'<article class="prose">{h}</article>'
                 + (f'<section class="pratique"><h2>Passer à la pratique</h2>{liens_recettes(rec, "../")}</section>' if rec else "")
                 + (f'<section class="suite"><h2>Architectures qui s\'appuient sur cette notion</h2>{liens_patterns(pats, "../")}</section>' if pats else "")
                 + pager_fiches(PARCN[i - 1] if i > 0 else None, PARCN[i + 1] if i + 1 < len(PARCN) else None))
        page(f"notions/{nid}.html", n["title"], corps, side=toc_html(toks, profond=False) + fratrie(PARCN, nid, num_not, "Notions"))
        add_search(n["title"], f"notions/{nid}.html", n.get("resume", "") + " " + n["body"], "Notion")
    page("notions/index.html", "Notions",
         '<h1>Notions</h1><p class="lead">Une idée du cours par fiche : un schéma, un exemple de la clinique, les erreurs fréquentes, un auto-test. Elles suivent l\'ordre des séances.</p>'
         + filtres() + familles(PARCN, INTRO_NOT, num_not, tds_de), fil=[], large=True)

def num_rec(r): return f'{FAM_IDX.get(r.get("famille"), 0)}.{r.get("ordre", "0")}'

def parcours_rec():
    """Recettes dans l'ordre du parcours : [(rid, recette)]"""
    return sorted(RECETTES.items(), key=lambda kv: (FAM_IDX.get(kv[1].get("famille"), 9), int(kv[1].get("ordre", "99") or 99)))

def build_recettes():
    PARC = parcours_rec(); POS = {rid: i for i, (rid, _) in enumerate(PARC)}
    for rid, r in RECETTES.items():
        h, toks = md_render(r["body"])
        notions = [n for n in lst(r.get("notions", "")) if n in NOTIONS]
        if len(notions) < 2: print("ATTENTION : recette avec moins de 2 notions :", rid)
        pats = PAT_PAR_RECETTE.get(rid, []); i = POS[rid]
        vus = USAGE_R[rid] or [(x, "") for x in lst(r.get("td", "")) if x in TDS]
        corps = (f'<h1>{esc(r["title"])}</h1><p class="lead">{inline(r.get("resume",""))}</p>'
                 + reperes([("À comprendre avant", "".join(f'<a href="../notions/{n}.html">{esc(NOTIONS[n]["title"])}</a>' for n in notions)), ("Dans les TD", liens_td(vus, "../"))])
                 + f'<article class="prose">{h}</article>'
                 + (f'<section class="suite"><h2>Architectures où cette recette sert</h2>{liens_patterns(pats, "../")}</section>' if pats else "")
                 + pager_fiches(PARC[i - 1] if i > 0 else None, PARC[i + 1] if i + 1 < len(PARC) else None))
        page(f"recettes/{rid}.html", r["title"], corps, side=toc_html(toks, profond=False) + fratrie(PARC, rid, num_rec, "Recettes"))
        add_search(r["title"], f"recettes/{rid}.html", r.get("resume", "") + " " + r["body"], "Recette")
        index_sections(h, f"recettes/{rid}.html", r["title"], "Recette")
    page("recettes/index.html", "Recettes",
         '<h1>Recettes</h1><p class="lead">Un geste technique par fiche : l\'objectif, le squelette de code, la vérification, les pièges. Adaptez le code, ne le recopiez pas tel quel.</p>'
         + filtres() + familles(PARC, {f[0]: f[2] for f in FAM_REC}, num_rec, lambda k, x: lst(x.get("td", ""))), fil=[], large=True)

FAMILLES = [("Outils et sources", "Donner au modèle de quoi lire ou agir"), ("Humain dans la boucle", "Garder la main sur les écritures"),
            ("Enchaînements et boucles", "Du workflow fixe à l'agent qui décide"), ("Plusieurs agents", "Répartir les rôles"), ("Interopérabilité", "Brancher des outils venus d'ailleurs")]

def build_patterns():
    comp = []
    for pid, p in PATTERNS.items():
        h, toks = md_render(p["body"])
        niv = int(p.get("niveau", "1") or 1)
        tds = lst(p.get("td", ""))
        notions = [n for n in lst(p.get("notions", "")) if n in NOTIONS]; recs = [r for r in lst(p.get("recettes", "")) if r in RECETTES]
        meta = reperes([("Famille", esc(p.get("famille", ""))), ("Complexité", f'<span class="niv" role="img" aria-label="{niv} sur 3">{"●" * niv}{"○" * (3 - niv)}</span>'), ("Coût en tokens", esc(p.get("cout", ""))),
                        ("Qui décide ?", esc(p.get("controle", ""))), ("Dans les TD", " ".join(f'<a href="../td/{x}.html">{TDS[x][0]}</a>' for x in tds if x in TDS))])
        aka = f'<p class="note">Aussi appelé : {esc(p["aka"])}</p>' if p.get("aka") else ""
        bas = (f'<section class="suite"><h2>Notions à connaître</h2><div class="liens">' + "".join(
            f'<a href="../notions/{n}.html"><b>{esc(NOTIONS[n]["title"])}</b><span>{inline(NOTIONS[n].get("resume",""))}</span></a>' for n in notions) + "</div></section>") if notions else ""
        pra = f'<section class="pratique"><h2>Pour l\'implémenter</h2>{liens_recettes(recs, "../")}</section>' if recs else ""
        autres = [q for q in PATTERNS if q != pid and (set(lst(PATTERNS[q].get("notions", ""))) & set(lst(p.get("notions", ""))))][:4]
        voisins = f'<section><h2>Architectures voisines</h2>{liens_patterns(autres, "../")}</section>' if autres else ""
        corps = (f'<h1>{esc(p["title"])}</h1><p class="lead">{inline(p.get("resume",""))}</p>{aka}{meta}'
                 f'<article class="prose">{h}</article>{bas}{pra}{voisins}')
        page(f"architectures/{pid}.html", p["title"], corps, side=toc_html(toks, profond=False)
             + '<nav aria-label="Toutes les architectures"><p>Architectures</p><ul>' + "".join(f'<li><a href="{q}.html"{" aria-current=page" if q == pid else ""}>{esc(PATTERNS[q]["title"])}</a></li>' for q in PATTERNS) + "</ul></nav>")
        add_search(p["title"], f"architectures/{pid}.html", p["body"] + " " + p.get("resume", "") + " " + p.get("aka", ""), "Architecture")
        comp.append((pid, p, niv, tds))
    lignes = "".join(f'<tr><td><a href="{pid}.html"><strong>{esc(p["title"])}</strong></a></td><td>{esc(p.get("probleme", p.get("resume", "")))}</td><td>{esc(p.get("controle", ""))}</td><td>{esc(p.get("cout", ""))}</td>'
                     f'<td>{" ".join(TDS[t][0] for t in tds if t in TDS)}</td></tr>' for pid, p, niv, tds in comp)
    sect = ""
    for fam, sous in FAMILLES:
        cs = [c for c in comp if c[1].get("famille") == fam]
        if not cs: continue
        sect += f'<section class="famrec"><h2>{fam}</h2><p class="intro">{sous}</p><div class="rangs">' + "".join(
            f'<a class="rec" href="{pid}.html"><span class="num"></span><b>{esc(p["title"])}</b><span class="res">{inline(p.get("resume", ""))}</span><span class="ou">{", ".join(TDS[x][0] for x in tds if x in TDS)}</span></a>'
            for pid, p, niv, tds in cs) + "</div></section>"
    idx = ('<h1>Architectures d\'agents</h1><p class="lead">Les montages que nous explorons dans le cours, présentés comme des <strong>design patterns</strong> : une intention, un problème, une structure, une dynamique, des conséquences. Un pattern n\'est pas une recette de code : c\'est un choix d\'architecture que vous justifierez avec des mesures.</p>'
           '\n\n{{fig:spectre}}\n\n'
           '<h2>Choisir son pattern</h2><table><thead><tr><th>Votre besoin</th><th>Commencez par</th></tr></thead><tbody>'
           '<tr><td>Le modèle doit consulter ou modifier des données de l\'application</td><td><a href="assistant-a-outils.html">Assistant à outils</a></td></tr>'
           '<tr><td>Transformer un texte libre en décision exploitable par le code</td><td><a href="triage-structure.html">Triage structuré</a></td></tr>'
           '<tr><td>Une écriture ne doit jamais partir sans validation humaine</td><td><a href="confirmation-humaine.html">Proposer, puis confirmer</a></td></tr>'
           '<tr><td>Une source externe (API, agenda) rend les tests fragiles</td><td><a href="port-et-adaptateur.html">Port et adaptateur</a></td></tr>'
           '<tr><td>Un gros corpus ne tient pas, ou coûte trop cher, dans le prompt</td><td><a href="outil-de-recherche.html">Outil de recherche</a></td></tr>'
           '<tr><td>Le déroulé est connu à l\'avance</td><td><a href="chaine-de-prompts.html">Chaîne de prompts</a> (workflow)</td></tr>'
           '<tr><td>Le déroulé dépend de ce que l\'on découvre en route</td><td><a href="agent-react.html">Agent ReAct</a>, <strong>avec</strong> <a href="boucle-bornee.html">boucle bornée</a></td></tr>'
           '<tr><td>On veut limiter les erreurs d\'un agent</td><td><a href="acteur-critique.html">Acteur–critique</a></td></tr>'
           '<tr><td>Une tâche se découpe en sous-tâches indépendantes</td><td><a href="superviseur-travailleurs.html">Superviseur–travailleurs</a></td></tr>'
           '<tr><td>Un agent lit des textes écrits par des tiers</td><td><a href="moindre-privilege.html">Séparation des rôles et moindre privilège</a></td></tr>'
           '<tr><td>Les outils sont fournis par un autre programme</td><td><a href="serveur-d-outils-mcp.html">Serveur d\'outils (MCP)</a></td></tr>'
           '</tbody></table>' + sect +
           '<h2>Comparer d\'un coup d\'œil</h2><table><thead><tr><th>Pattern</th><th>Problème résolu</th><th>Qui décide ?</th><th>Coût en tokens</th><th>Vu en</th></tr></thead><tbody>' + lignes + '</tbody></table>'
           '<div class="callout"><strong>Règle d\'ingénieur.</strong> Prenez l\'architecture la plus simple qui résout le problème, puis <strong>mesurez</strong> avant d\'en changer. Au TD5, le workflow classique est la référence à laquelle comparer les agents ; au TD6, le score du jeu fait foi.</div>')
    h, _ = md_render(idx)
    page("architectures/index.html", "Architectures", h.replace('<a class="headerlink"', '<a class="headerlink" hidden'), fil=[], large=True)

# ----------------------------------------------------------------------------- pages transverses
def collecter_sections(titre_h2):
    res = []
    for td, (num, theme, _, fichier, _) in TDS.items():
        t = (CONTENT / "sujets" / fichier).read_text(encoding="utf-8")
        m = re.search(rf"^## {titre_h2}\n(.*?)(?=^## |\Z)", t, flags=re.S | re.M)
        if m: res.append((td, num, theme, m.group(1).strip()))
    return res

def build_depannage():
    parts = ['<h1>Dépannage</h1><p class="lead">Tapez un mot du message d\'erreur ou ce que vous observez. Tous les symptômes connus des six TD sont ici.</p>'
             '<label class="cherche">Votre symptôme<input id="symptome" type="search" autocomplete="off" placeholder="409, connection refused, vide, lent…"></label><p id="nb" role="status"></p>'
             f'<p class="note">Votre panne n\'est pas dans la liste et vous l\'avez résolue ? <a href="{lien_issue("4-proposition.yml", "depannage.html")}">Ajoutez-la</a> pour les suivants.</p>'
             '<section class="card"><h2 class="nodot">Trois vérifications, dans l\'ordre</h2><ol><li><code>curl -u gribouille:gribouille localhost:8080/api/diagnostic/modele</code> répond <code>"statut":"OK"</code>.</li>'
             '<li>Le profil attendu est actif. Le journal de démarrage affiche <em>The following profiles are active</em>.</li>'
             '<li>L\'erreur persiste avec le profil <code>simule</code> ? C\'est votre code. Elle disparaît ? C\'est le modèle.</li></ol>'
             '<p>La méthode complète : <a href="recettes/diagnostiquer-une-panne.html">diagnostiquer une panne en cinq minutes</a>.</p></section>']
    commun = [("commun", "Tous les TD", "", (CONTENT / "depannage-commun.md").read_text(encoding="utf-8"))]
    for td, num, theme, txt in commun + collecter_sections("En cas de blocage"):
        h, _ = md_render(txt)
        h = qui_fait(h)
        titre = f'<a href="td/{td}.html">{num}</a> {esc(theme)}' if theme else "Démarrage et modèle, dans tous les TD"
        parts.append(f'<section class="sympt" id="{td}"><h2>{titre}</h2>{h}</section>')
        for lig in re.findall(r"<tr>(.*?)</tr>", h, flags=re.S):
            c = [propre(x) for x in re.findall(r"<td[^>]*>(.*?)</td>", lig, flags=re.S)]
            if len(c) >= 2: SEARCH.append({"t": c[0], "p": num, "u": f"depannage.html#{td}", "g": "Dépannage", "x": ". ".join(c[1:])})
    add_search("Dépannage", "depannage.html", "erreur panne symptôme blocage", "Aide")
    page("depannage.html", "Dépannage", "".join(parts))

def build_ressources():
    parts = ['<h1>Ressources</h1><p class="lead">Documentations et lectures citées dans les sujets, par TD. Les extraits de code des sujets sont des repères : <strong>la documentation de la version fournie fait foi</strong>.</p>']
    for td, num, theme, txt in collecter_sections("Ressources"):
        h, _ = md_render(txt)
        parts.append(f'<section id="{td}"><h2><a href="td/{td}.html">{num}</a> {esc(theme)}</h2>{h}</section>')
        add_search(f"Ressources {num}", f"ressources.html#{td}", txt, "Ressource")
    page("ressources.html", "Ressources", "".join(parts))

AVANT = {"cm1": ["td1", "td2"], "cm2": ["td3", "td4", "td5"], "cm3": ["td6"]}
def build_cours():
    (OUT / "cours").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "deck.css").write_text(CM.css_shadow(), encoding="utf-8")
    cartes = []
    for cm, (nom, a, b_, resume) in CM.CMS.items():
        sl = CM.slides(cm)
        pdf = ROOT / "cours" / f"{nom}.pdf"
        if pdf.exists(): shutil.copy(pdf, OUT / "cours" / pdf.name)
        btn_pdf = f'<a class="btn" href="{nom}.pdf">Télécharger le PDF ({pdf.stat().st_size // 1024} Ko)</a> ' if pdf.exists() else ""
        index, corps = [], []
        for s in sl:
            if s["debut"]:
                index.append(f'<li><a href="#{s["id"]}">{esc(s["debut"])}</a></li>')
                corps.append(f'<h2 class="sect">{esc(s["debut"])}</h2>')
            corps.append(f'<figure class="slide" id="{s["id"]}" data-n="{s["i"] + 1}"><div class="stage"><div class="deck" style="--pg:&quot;{s['i'] + 1}&quot;"><template shadowrootmode="open"><link rel="stylesheet" href="../assets/deck.css">{s["html"]}</template></div></div>'
                         f'<figcaption><a href="#{s["id"]}">#{s["i"] + 1}</a> · {esc(s["titre"] or s["id"])}</figcaption></figure>')
            add_search(f"{s['titre'] or s['id']}", f"cours/{cm}.html#{s['id']}", nom + " " + re.sub(r"<[^>]+>", " ", s["html"]), "Cours")
        side = f'<nav class="toc" aria-label="Sommaire"><p>{nom}</p><ul>{"".join(index)}</ul></nav>'
        entete = (f'<h1>{nom}. {esc(resume)}</h1>'
                  f'<p class="lead">{len(sl)} diapositives. Cliquez sur l\'une d\'elles pour l\'agrandir, puis naviguez avec les flèches du clavier.</p>'
                  f'<p>{btn_pdf}<a class="btn ghost" href="{GITHUB}/tree/main/cours">Sources sur GitHub</a></p>'
                  '<div class="vue"><span id="l-vue">Afficher</span><span class="seg" role="group" aria-labelledby="l-vue"><button type="button" data-d="grand" aria-pressed="true">En grand</button><button type="button" data-d="vign" aria-pressed="false">En vignettes</button></span></div>')
        page(f"cours/{cm}.html", nom, entete + f'<div id="diapos">{"".join(corps)}</div>', side=side,
             extra_head='<link rel="preconnect" href="https://fonts.googleapis.com">'
                        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400..700&family=Inter:wght@400;600&family=JetBrains+Mono:wght@400;600&display=swap">'
                        '<script src="../assets/cours.js" defer></script>')
        cartes.append(f'<li><a href="{cm}.html"><span class="n">{nom}</span><b>{esc(resume)}</b><span class="l">{esc(", ".join(TDS[x][0] for x in AVANT[cm]))}</span><span class="l">{len(sl)} diapositives</span></a></li>')
    page("cours/index.html", "Cours",
         '<h1>Cours</h1><p class="lead">Les diapositives des trois cours magistraux, et les TD que chacun prépare.</p>'
         f'<ul class="seances">{"".join(cartes)}</ul>'
         '<p class="note">Les PDF sont aussi dans le dossier <code>cours/</code> du dépôt étudiant, avec les sources des diapositives.</p>')

def build_commun():
    t = (CONTENT / "sujets" / "00-informations-communes.md").read_text(encoding="utf-8")
    h, tokens = md_render(re.sub(r"^# .*\n", "", t, count=1))
    h = lier_fiches(qui_fait(h), "")
    page("commun.html", "Organisation et règles", f'<h1>Organisation et règles</h1><article class="sujet">{h}</article>', side=toc_html(tokens))
    index_sections(h, "commun.html", "Organisation et règles", "Aide")

def build_preparation():
    t = (CONTENT / "preparation.md").read_text(encoding="utf-8")
    h, tokens = md_render(t)
    n = iter(range(1, 99))
    h = re.sub(r"<li>\[ \] (.*?)</li>", lambda m: f'<li class="task"><label><input type="checkbox" data-k="prep-c{next(n)}"> {m.group(1)}</label></li>', h, flags=re.S)
    page("preparation.html", "Préparer son ordinateur", f'<h1>Préparer son ordinateur</h1><article class="sujet">{h}</article>', side=toc_html(tokens))
    index_sections(h, "preparation.html", "Préparer son ordinateur", "Aide")

def build_credits():
    t = (CONTENT / "credits.md").read_text(encoding="utf-8")
    h, tokens = md_render(t)
    page("credits.html", "Crédits", f'<h1>Crédits et usage de l\'IA</h1><article class="sujet">{h}</article>', side=toc_html(tokens))
    add_search("Crédits : usage de l'IA pour concevoir le cours (fournisseur, modèle, tokens)", "credits.html", t, "Aide")

def build_outils():
    t = (CONTENT / "outils.md").read_text(encoding="utf-8")
    h, tokens = md_render(t)
    h = h.replace('src="img/', 'src="td/img/')
    page("outils.html", "Outils", f'<h1>Outils : voir ce que font vos agents</h1><article class="sujet">{h}</article>', side=toc_html(tokens))
    index_sections(h, "outils.html", "Outils", "Outil")

def build_code():
    lignes = []
    for td, (num, theme, dossier, fichier, _) in TDS.items():
        t = (CONTENT / "sujets" / fichier).read_text(encoding="utf-8")
        m = re.search(r"^\| ([^|\n]*Fourni[^|\n]*) \| ([^|\n]*) \|\n\| ?-+.*?\n\| (.*?) \| (.*?) \|\s*$"
                      r"|^\| (Vous écrivez[^|\n]*) \| ([^|\n]*Fourni[^|\n]*) \|\n\| ?-+.*?\n\| (.*?) \| (.*?) \|\s*$", t, flags=re.M)
        assert m, f"{fichier} : tableau « Fourni / À vous » introuvable"
        fourni, ecrit = (m.group(3), m.group(4)) if m.group(1) else (m.group(8), m.group(7))
        ecrit, fourni = qui_fait(inline(ecrit)), qui_fait(inline(fourni))
        nb = len(TODOS[td])
        lignes.append(f'<section class="card" id="{td}"><h2 class="nodot"><a href="td/{td}.html">{num}</a> <code>{dossier}</code></h2>'
                      f'<p><a class="btn" href="{GITHUB}/tree/main/{dossier}">Ouvrir sur GitHub</a> {lien_zip(td)} '
                      f'<span class="cnt">{nb} marqueur{"s" if nb > 1 else ""} TODO</span></p>'
                      f'<div class="grid2"><div><h3>Vous écrivez</h3><p>{ecrit}</p></div><div><h3>Fourni</h3><p>{fourni}</p></div></div></section>')
    page("code.html", "Carte du code",
         '<h1>Carte du code</h1><p class="lead">Ce que contient chaque dossier de départ : ce que vous écrivez, ce qui est fourni. Chaque dossier est le corrigé du TD précédent, le code fourni du TD et des squelettes à compléter.</p>'
         '<div class="card"><h2 class="nodot">Mettre en place son dossier</h2><ol><li>Clonez le dépôt (recommandé) : <code>git clone ' + GITHUB + '.git</code>. Sans Git, téléchargez le dossier du TD ci-dessous, ou <a href="' + ZIP_COMPLET + '">tout le dépôt en ZIP</a>.</li>'
         '<li>Ouvrez <strong>un dossier de TD</strong> dans l\'IDE, pas la racine. Pas encore installé ? <a href="preparation.html">Préparer son ordinateur</a>.</li>'
         '<li>Lancez : <code>mvn spring-boot:run -Dspring-boot.run.profiles=…</code></li><li>Cherchez les marqueurs <code>// TODO TDn</code> (Eclipse : vue <em>Tasks</em> ; IntelliJ : fenêtre <em>TODO</em>).</li>'
         '<li>En retard ? Repartez du dossier du TD suivant : rien n\'est perdu.</li></ol></div>' + "".join(lignes))
    add_search("Carte du code : dossiers de départ, TODO", "code.html", "dossier de départ todo squelette fourni à écrire", "Code")

CROISSANCE = {   # ce que chaque TD ajoute à l'application
    "td1": "La clinique existe, sans IA. Vous décidez où placer chaque règle, pour qu'aucun client ne puisse la contourner.",
    "td2": "Un modèle répond en français et appelle les méthodes de la clinique. Il propose un rendez-vous, une personne confirme.",
    "td3": "Quatre sources hors de la clinique. Vous mesurez ce que coûte chaque façon de les donner au modèle.",
    "td4": "Le modèle choisit lui-même la suite de ses actions. Vous écrivez la boucle, et surtout ce qui l'arrête.",
    "td5": "Le travail se partage entre deux agents, et chacun n'a que les outils de son rôle.",
    "td6": "Vos agents jouent dans une autre application, reliée par le protocole MCP. Le score dit quelle architecture tient.",
}

def schema_croissance():
    B = lambda x, y, w, h, a, b="": (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5"/><text x="{x + w / 2}" y="{y + h / 2 + (-3 if b else 5)}" text-anchor="middle">{a}</text>'
                                     + (f'<text class="p" x="{x + w / 2}" y="{y + h / 2 + 16}" text-anchor="middle">{b}</text>' if b else ""))
    F = lambda *ds: "".join(f'<path d="{d}"/>' for d in ds)
    g = {1: B(10, 346, 200, 58, "Pages et API", "pour le personnel") + B(250, 346, 190, 58, "Règles métier", "le service") + B(480, 346, 190, 58, "Base de données", "dossiers et rendez-vous") + F("M210 375H246", "M440 375H476"),
         2: B(250, 14, 190, 58, "Modèle", "de langage") + B(250, 128, 190, 58, "Dr Gribouille", "le chat et sa mémoire") + B(250, 242, 190, 58, "Outils internes", "lire, proposer") + F("M345 128V76", "M345 186V238", "M345 300V342"),
         3: B(480, 128, 190, 58, "Wikipédia, tarifs", "le web, un fichier Excel") + B(480, 242, 190, 58, "Remèdes, agenda", "une base, un calendrier") + F("M440 150H476", "M440 168H460V271H476"),
         4: B(10, 128, 200, 58, "Agent", "une boucle, des arrêts") + F("M210 146H230V43H246", "M110 186V271H246"),
         5: B(10, 14, 200, 58, "Deux rôles", "vétérinaire et gardien") + F("M110 72V124"),
         6: B(480, 14, 190, 58, "Jeu de la clinique", "relié par MCP") + F("M170 72V100H575V76")}
    corps = "".join(f'<g class="g" data-n="{n}">{x}</g>' for n, x in sorted(g.items(), reverse=True))
    desc = " ".join(f"{TDS[k][0]} : {v}" for k, v in CROISSANCE.items())
    return (f'<svg viewBox="0 0 680 418" role="img" aria-label="Ce que chaque TD ajoute à l\'application. {esc(desc)}"><defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z"/></marker></defs>{corps}</svg>')

def build_index(totaux):
    lignes = ""
    for s in SEANCES:
        if s in TDS:
            num, theme, _, _, livrable = TDS[s]
            lignes += (f'<li><a href="td/{s}.html"><span class="n">{num}</span><b>{esc(theme)}</b><span class="l">{esc(livrable)}</span>'
                       f'<span class="progress" data-prefix="{s}-" data-total="{totaux[s]}"><span class="bar"><i></i></span><span class="pct">0 %</span></span></a></li>')
        else: lignes += f'<li><a class="cm" href="cours/{s}.html"><span class="n">{CM.CMS[s][0]}</span><b>{esc(CM.CMS[s][3])}</b></a></li>'
    onglets = "".join(f'<button type="button" aria-pressed="false">{TDS[k][0]}</button>' for k in TDS)
    dits = "".join(f'<p class="dit"><b>{esc(TDS[k][1])}</b>{esc(CROISSANCE[k])} <a href="td/{k}.html">Ouvrir le {TDS[k][0]}</a></p>' for k in TDS)
    hero = f"""<section class="hero"><div><div><h1>Une clinique, six TD, et des agents à garder sous contrôle</h1>
<p class="lead">Vous partez d'une application Spring Boot ordinaire. À chaque TD, elle gagne une capacité. À la fin, une équipe d'agents soigne des créatures fantastiques, et vous savez expliquer ses réussites comme ses échecs.</p>
<p><a class="btn" id="reprendre" href="td/td1.html" hidden>Reprendre</a><a class="btn" id="premier" href="preparation.html">Préparer mon ordinateur</a><a class="btn ghost" href="td/td1.html">Ouvrir le TD1</a></p></div>
<div class="crois"><div class="seg" role="group" aria-label="Voir l'application à la fin de chaque TD" hidden>{onglets}</div>{schema_croissance()}{dits}</div></div></section>"""
    corps = f"""<h2 style="margin-top:.6em">De quoi avez-vous besoin ?</h2>
<div class="besoin"><a href="depannage.html"><b>J'ai une erreur</b><span>Cherchez-la par son message ou son symptôme.</span></a>
<a href="notions/index.html"><b>Je ne comprends pas une idée du cours</b><span>Une fiche par notion, avec un schéma et un auto-test.</span></a>
<a href="recettes/index.html"><b>Je ne sais pas comment l'écrire</b><span>Des recettes : squelette de code, vérification, pièges.</span></a>
<a href="code.html"><b>Je cherche le code de départ</b><span>Un dossier par TD, sur GitHub ou en ZIP.</span></a></div>
<h2>Les séances</h2><ul class="seances">{lignes}</ul>
<p class="note">Votre progression reste dans ce navigateur. Personne d'autre ne la voit.</p>
<h2>Pendant un TD</h2>
<p>Suivez les étapes dans l'ordre. Chacune se termine par un <strong>point de contrôle</strong> : s'il échoue, ne continuez pas. Ouvrez un indice, un seul à la fois, puis la notion ou la recette liée.</p>
<p>Un assistant IA est autorisé en TD : notez ce que vous lui demandez, et ce que vous vérifiez.</p>
<div class="gestes"><div><h3><a href="recettes/profils-lancement.html">Lancer avec un profil</a></h3><pre><code>mvn spring-boot:run \\
 -Dspring-boot.run.profiles=lmstudio</code></pre></div>
<div><h3><a href="recettes/verifier-modele.html">Vérifier le modèle</a></h3><pre><code>curl -u gribouille:gribouille \\
 localhost:8080/api/diagnostic/modele</code></pre></div>
<div><h3><a href="recettes/journal.html">Tenir son journal</a></h3><p>5 à 10 lignes par TD dans <code>JOURNAL.md</code>. Il prépare la comparaison du TD6.</p></div></div>
<p class="callout"><strong>Évaluation.</strong> Deux évaluations sont prévues, à mi-parcours et en fin d'UE. Leur forme n'est pas encore fixée. <a href="commun.html">Organisation et règles</a></p>"""
    page("index.html", "Accueil", corps, hero=hero, large=True)

def build_contribuer():
    t = (CONTENT / "contribuer.md").read_text(encoding="utf-8")
    h, tokens = md_render(t)
    formulaires = '<div class="liens">' + "".join(f'<a href="{lien_issue(f)}"><b>{esc(n)}</b><span>{esc(d)}</span></a>' for f, n, d in FORMULAIRES) + f'</div><p><a class="btn ghost" href="{GITHUB}/issues">Lire les issues déjà ouvertes</a></p>'
    h = h.replace("<p>{{formulaires}}</p>", formulaires)
    page("contribuer.html", "Améliorer le cours", f'<h1>Améliorer le cours</h1><article class="sujet">{h}</article>', side=toc_html(tokens))
    index_sections(h, "contribuer.html", "Améliorer le cours", "Aide")
    add_search("Améliorer le cours : ouvrir une issue GitHub", "contribuer.html", "signaler erreur critique proposition contribuer issue", "Aide")

def build_404():
    page("404.html", "Page introuvable", '<h1>Cette page n\'existe pas</h1><p class="lead">L\'adresse est incomplète, ou la page a changé de nom.</p><p><button class="btn" type="button" data-chercher>Rechercher dans le site</button><a class="btn ghost" href="index.html">Retour à l\'accueil</a></p>', root=SITE_URL, fil=[])

def build_hors_ligne():
    """Service worker : réseau d'abord, copie locale si le réseau tombe (salle de TD saturée)."""
    base = ["./", "index.html", "depannage.html", "preparation.html", "commun.html", "contribuer.html", "code.html", "notions/index.html", "recettes/index.html"] + [f"td/{k}.html" for k in TDS] \
        + [f"notions/{k}.html" for k in NOTIONS] + [f"recettes/{k}.html" for k in RECETTES] + [f"assets/{x}" for x in ("site.css", "site.js", "pygments.css", "search-index.json")] + [f"assets/fonts/{x.name}" for x in sorted((SITE / "assets" / "fonts").glob("*.woff2"))]
    import hashlib
    v = hashlib.sha256(b"".join((OUT / (b if b != "./" else "index.html")).read_bytes() for b in base)).hexdigest()[:12]
    js = (SITE / "assets" / "sw.js").read_text(encoding="utf-8").replace("__VERSION__", v).replace("__PAGES__", json.dumps(base))
    (OUT / "sw.js").write_text(js, encoding="utf-8"); (OUT / "assets" / "sw.js").unlink()

# ----------------------------------------------------------------------------- main
def main():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copytree(SITE / "assets", OUT / "assets")
    if (CONTENT / "sujets" / "img").exists(): shutil.copytree(CONTENT / "sujets" / "img", OUT / "td" / "img")   # images des sujets (chemin relatif identique à celui du dépôt)
    sombre = HtmlFormatter(style="github-dark").get_style_defs('[data-theme="dark"] .codehilite')
    clair = HtmlFormatter(style="xcode").get_style_defs(".codehilite")
    garder = lambda css: "\n".join(l for l in css.splitlines() if re.search(r"\.codehilite \.\w+ ?\{", l) and ".err " not in l)   # couleurs des mots seulement : fond et cadre viennent de site.css
    (OUT / "assets" / "pygments.css").write_text(garder(clair).replace("#836C28", "#6A5520") + "\n" + garder(sombre), encoding="utf-8")
    ZIPS.update(construire_zips())
    totaux = {td: build_td(td) for td in TDS}
    build_notions(); build_recettes(); build_patterns(); build_depannage(); build_ressources(); build_cours(); build_commun(); build_code(); build_outils(); build_preparation(); build_credits(); build_index(totaux); build_contribuer(); build_404()
    (OUT / "assets" / "search-index.json").write_text(json.dumps(SEARCH, ensure_ascii=False), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    build_hors_ligne()
    if SANS_LIEN: print("titres cités sans fiche correspondante :", ", ".join(sorted(SANS_LIEN)))
    print(f"site généré : {len(list(OUT.rglob('*.html')))} pages dans {OUT}")

if __name__ == "__main__":
    main()
