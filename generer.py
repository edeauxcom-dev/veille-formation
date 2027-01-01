"""Génère index.html depuis editions/AAAA-MM.json et REFUSE de publier si une règle n'est pas respectée.
Usage : python3 generer.py 2027-01"""
import sys,json,re,glob,html
from datetime import date,datetime
MOIS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
slug=sys.argv[1]; an,mo=map(int,slug.split('-'))
d=json.load(open(f'editions/{slug}.json',encoding='utf8')); g=json.load(open('gabarit.json',encoding='utf8'))
pub=datetime.strptime(d['publie_le'],'%d/%m/%Y').date()
debut=date(an-1,12,1) if mo==1 else date(an,mo-1,1)
CONF={'certain':'✅ Certain 95-100 %','fiable':'🟢 Fiable 80-94 %','probable':'🟡 Probable 60-79 %'}
err=[]; vus=set(); anciens=set()
for f in glob.glob('editions/*.json'):
    if slug not in f:
        for s in ('pedago','reg'): anciens|={a['url'] for a in json.load(open(f,encoding='utf8'))[s]}
if (pub.year,pub.month)!=(an,mo): err.append('publie_le hors du mois de l\'édition')
for s in ('pedago','reg'):
    if not 3<=len(d[s])<=8: err.append(f'{s} : {len(d[s])} articles (3 à 8 attendus)')
    for a in d[s]:
        t=a['titre']
        try: j=datetime.strptime(a['date'],'%d/%m/%Y').date()
        except ValueError: err.append(f'{t} : date absente ou invalide'); continue
        if not debut<=j<=pub: err.append(f'{t} : {a["date"]} hors fenêtre ({debut:%d/%m/%Y} - {pub:%d/%m/%Y})')
        if not a['url'].startswith('https://'): err.append(f'{t} : URL invalide')
        if a['url'] in vus or a['url'] in anciens: err.append(f'{t} : source déjà utilisée')
        vus.add(a['url'])
        if a['confiance'] not in CONF: err.append(f'{t} : confiance insuffisante ou absente')
for s in ('pedago','reg'):
    noms=[a['source'].split(',')[0].strip().lower() for a in d[s]]
    for n in sorted(set(noms)):
        if noms.count(n)>2: err.append(f'{s} : {noms.count(n)} articles de "{n}" (2 maximum par média)')
    for a in d[s]:
        b=a.get('recoupe')
        if b and (not b['url'].startswith('https://') or b['url'].split('/')[2]==a['url'].split('/')[2]): err.append(a['titre']+' : le recoupement doit venir d\'un autre site')
if re.search(r'\[\d+\]',json.dumps(d,ensure_ascii=False)): err.append('renvois [1] résiduels')
if err: sys.exit('PUBLICATION REFUSÉE\n- '+'\n- '.join(err))
def e(x):
    x=re.sub(r' (?=[:;?!€%])|(?<=\d) (?=\d{3}\b)|(?<=n°) |(?<=\d) (?=Md€)','\u00a0',str(x)); return html.escape(x)
m=MOIS[mo-1]; acc=['acc-em','acc-mt','acc-sl','acc-fi']
def carte(i,a):
    lim=f'<p class="card-limite">À nuancer : {e(a["limite"])}</p>' if a.get('limite') else ''
    rec=f'<p class="card-limite">{e(a["recoupe"].get("libelle","Recoupé avec"))} : <a href="{html.escape(a["recoupe"]["url"])}" target="_blank" rel="noopener">{e(a["recoupe"]["source"])}</a></p>' if a.get('recoupe') else ''
    return f'''<article class="card"><div class="card-accent {acc[i%4]}"></div><div class="card-body"><div class="card-tag">{e(a["theme"])}</div><h3 class="card-title">{e(a["titre"])}</h3><div class="card-meta"><span class="conf">{CONF[a["confiance"]]}</span></div><p>{e(a["resume"])}</p><ul>{"".join(f"<li>{e(x)}</li>" for x in a["points"])}</ul><div class="card-tendance">⚡ En pratique : {e(a["pratique"])}</div>{rec}{lim}</div><div class="card-footer"><span>{a["date"]} · {e(a["source"])}</span><a href="{e(a["url"])}" target="_blank" rel="noopener" class="card-source-link">Lire la source →</a></div></article>'''
def ban(ic,cl,img,t,s): return f'<div class="section-banner"><img src="https://images.unsplash.com/{img}?w=1000&q=80" alt=""><div class="section-banner-overlay"><div class="section-banner-icon {cl}" aria-hidden="true">{ic}</div><div class="section-banner-text"><h2>{t}</h2><p>{s} · {m} {an}</p></div></div></div>'
grille=lambda s:'<div class="cards-grid">'+''.join(carte(i,a) for i,a in enumerate(d[s]))+'</div>'
prio=''.join(f'<div class="priority-card p{i}"><div class="priority-num">{i}</div><div class="priority-role">{e(p["role"])}</div><h3>{e(p["titre"])}</h3><p>{e(p["texte"])}</p></div>' for i,p in enumerate(d['priorites'],1))
chif=''.join(f'<div class="chiffre-item c{i}"><div class="chiffre-val">{e(c["valeur"])}</div><div class="chiffre-label">{e(c["label"])}</div></div>' for i,c in enumerate(d['chiffres'],1))
act=''.join(f'<div class="action-item"><div class="action-num">{i}</div><div class="action-text">{e(x)}</div></div>' for i,x in enumerate(d['actions'],1))
rad=''.join(f'<div class="radar-item"><div class="radar-horizon">{e(r["quand"])}</div><h4>{e(r["titre"])}</h4><p>{e(r["texte"])}</p></div>' for r in d['radar'])
page=f'''<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>Veille Formation e-Déaux - {m} {an}</title><link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet"><style>{g["css"]}</style></head><body><div class="print-bar"><button class="btn-print" onclick="window.print()">Imprimer</button><button class="btn-pdf" onclick="savePDF()">Sauvegarder PDF</button></div><header><div class="header-photo"></div><div class="header-overlay"></div>{g["svg"]}<div class="header-inner"><div><div class="header-badge">Veille mensuelle · Formation professionnelle</div><h1>La veille qui<br><span>fait la différence</span></h1><p class="header-sub">Pédagogie · IA · Réglementation · Financement · Emploi</p></div><div><div class="date-display">{m}</div><div class="date-year">{an}</div></div></div></header><nav class="nav-tabs"><div class="nav-tabs-inner"><button class="tab-btn active" onclick="showTab('pedago',this)">🎓 Pédagogie et IA</button><button class="tab-btn" onclick="showTab('reg',this)">⚖️ Réglementation et emploi</button><button class="tab-btn" onclick="showTab('synthese',this)">📊 Synthèse et actions</button></div></nav><main><div id="tab-pedago" class="tab-content active"><p class="intro">{e(d["intro"])}</p>{ban("🎓","icon-em","photo-1509062522246-3755977927d7","Pédagogie et innovation","Ingénierie · Ludopédagogie · IA · Sciences cognitives")}{grille("pedago")}</div><div id="tab-reg" class="tab-content">{ban("⚖️","icon-sl","photo-1589829545856-d10d557cf95f","Réglementation et emploi","CPF · Apprentissage · Financement · Insertion")}{grille("reg")}</div><div id="tab-synthese" class="tab-content">{ban("📊","icon-mt","photo-1552664730-d307ca884978","Synthèse et plan d'action","Priorités · Actions · Radar")}<div class="infographie"><div class="infographie-title">🏆 Les 3 priorités du mois</div><div class="priority-grid">{prio}</div><div class="chiffres-grid">{chif}</div></div><div class="actions-block"><h3>🛠️ À faire ce mois-ci</h3>{act}</div><div class="radar-section"><h3>🔭 À surveiller</h3><div class="radar-grid">{rad}</div></div></div></main><footer><strong>Veille mensuelle e-Déaux</strong> · Sources publiées entre le {debut:%d/%m/%Y} et le {pub:%d/%m/%Y}, ouvertes et datées une à une · Recherche et rédaction assistées par IA (Claude) · <strong>{m} {an}</strong></footer><script>{g["js"]}</script></body></html>'''
open('index.html','w',encoding='utf8').write(page); print(f'OK {slug} : {len(d["pedago"])}+{len(d["reg"])} articles, fenêtre {debut} -> {pub}')
