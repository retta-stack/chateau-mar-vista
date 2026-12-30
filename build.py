#!/usr/bin/env python3
"""Assemble the Chateau Mar Vista site: src/<page>.html bodies + shared head, nav and footer -> site/<page>.html.

Each src file starts with a front-matter block:
    ---
    title: ...
    description: ...
    nav: stay            (which nav item is active; blank for none)
    hero: yes|no         (yes = transparent nav over a photo)
    ---
Run: python3 build.py
"""
import pathlib, re

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "site"
AIRBNB = "https://www.airbnb.com/rooms/48018673"

NAV_ITEMS = [("stay", "stay.html", "The House"), ("gallery", "gallery.html", "Gallery"),
             ("experiences", "experiences.html", "Experiences"), ("gather", "index.html#gather", "Gather"),
             ("guests", "index.html#reviews", "Guests"), ("plan", "plan.html", "Plan")]

SEARCH = ("A luxury vacation rental website for a six-bedroom hillside villa above Playa Hermosa, Costa Rica. "
          "Visitors browse the house, a photo gallery, local experiences and group stays, and send a booking inquiry. "
          "Warm sand and sea tones with elegant serif headings and full-bleed photography, in the style of a boutique estate or villa site.")

HOT = r"""<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>"""


def head(title, desc):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{SEARCH}">
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="img/cover.jpg">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<meta name="theme-color" content="#123f52">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,300;1,400;1,500&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css">
</head>
<body>
"""


def nav(active, hero):
    lis = "".join(f'<li><a href="{href}"{" class=\"on\"" if key == active else ""}>{label}</a></li>' for key, href, label in NAV_ITEMS)
    cls = "top" if hero else "top always"
    return f"""<nav class="{cls}" id="nav">
  <a href="index.html" class="logo">Mar Vista<small>Chateau · Costa Rica</small></a>
  <ul>{lis}</ul>
  <div class="nav-right">
    <a href="plan.html" class="btn">Reserve</a>
    <button class="burger" id="burger" aria-label="Menu">Menu</button>
  </div>
</nav>
"""


FOOT = f"""<footer>
  <div class="wrap">
    <div class="foot">
      <div>
        <div class="logo">Mar Vista<small>Chateau · Costa Rica</small></div>
        <p class="tag">A villa above the Pacific, high on the hill over Playa Hermosa.</p>
      </div>
      <div><h5>The House</h5><ul><li><a href="stay.html">Rooms &amp; spaces</a></li><li><a href="gallery.html">Gallery</a></li><li><a href="experiences.html">Experiences</a></li><li><a href="index.html#reviews">Guest reviews</a></li></ul></div>
      <div><h5>Gather</h5><ul><li><a href="index.html#gather">Family reunions</a></li><li><a href="index.html#gather">Holiday weeks</a></li><li><a href="index.html#gather">Celebrations</a></li><li><a href="index.html#gather">Small retreats</a></li></ul></div>
      <div><h5>Visit</h5><ul><li>Playa Hermosa, Guanacaste<br>Costa Rica</li><li>30 minutes from Liberia (LIR)</li><li><a href="plan.html">Plan your stay</a></li><li><a href="https://maps.google.com/?cid=7335984852195127769" target="_blank" rel="noopener">Google Maps</a></li><li><a href="{AIRBNB}" target="_blank" rel="noopener">Airbnb</a></li></ul></div>
    </div>
    <div class="legal"><span>© 2027 Chateau Mar Vista</span><span>Pura vida</span></div>
  </div>
</footer>
"""

FLOAT = '<a href="plan.html" class="float" id="float">Plan a Stay <span aria-hidden="true">→</span></a>\n'


def build():
    for src in sorted(SRC.glob("*.html")):
        if src.name.startswith("_"):
            continue
        text = src.read_text()
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        meta = dict(line.split(":", 1) for line in m.group(1).splitlines())
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body = text[m.end():].replace("{AIRBNB}", AIRBNB)
        hero = meta.get("hero", "no") == "yes"
        page = head(meta["title"], meta["description"]) + nav(meta.get("nav", ""), hero) + body + FOOT
        if src.stem != "plan":
            page += FLOAT
        page += '<script src="js/site.js"></script>\n'
        if "<form" in body:
            page += HOT + "\n"
        page += "</body>\n</html>\n"
        (OUT / src.name).write_text(page)
        print("built", src.name)


if __name__ == "__main__":
    build()
