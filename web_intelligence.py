"""Analyse hors ligne de HTML fourni par l'utilisateur, sans crawler."""
from html.parser import HTMLParser
from urllib.parse import urlsplit

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title=False
        self.title_parts=[]
        self.description=""
        self.viewport=False
        self.h1=0
        self.images=0
        self.missing_alt=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="title":
            self.title=True
        elif tag=="meta":
            name=(a.get("name") or "").lower()
            if name=="description":
                self.description=a.get("content") or ""
            elif name=="viewport":
                self.viewport=bool(a.get("content"))
        elif tag=="h1":
            self.h1+=1
        elif tag=="img":
            self.images+=1
            if "alt" not in a:
                self.missing_alt+=1
    def handle_endtag(self,tag):
        if tag=="title":
            self.title=False
    def handle_data(self,data):
        if self.title:
            self.title_parts.append(data)

def audit(html,url):
    if len(html)>2_000_000:
        raise ValueError("HTML trop volumineux")
    parsed=urlsplit(url)
    if parsed.scheme not in ("http","https") or not parsed.hostname:
        raise ValueError("URL invalide")
    p=PageParser()
    p.feed(html)
    p.close()
    checks={
        "https":parsed.scheme=="https",
        "title":bool("".join(p.title_parts).strip()),
        "description":bool(p.description.strip()),
        "viewport":p.viewport,
        "h1":p.h1==1,
        "alt_present":p.missing_alt==0,
    }
    return {"checks":checks,"opportunities":[k for k,v in checks.items() if not v],
            "scope":"HTML fourni uniquement; aucun test réseau, performance ou classement"}
