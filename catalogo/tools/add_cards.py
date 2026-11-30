#!/usr/bin/env python3
"""Insere cartoes novos no catalogo/index.html e atualiza as contagens.
Uso: python3.13 add_cards.py <index.html> <pasta_das_miniaturas>
A lista CARDS abaixo descreve o que entra em cada secao."""
import sys, html, base64, os, re

e = html.escape
D = "https://drive.google.com/file/d/{}/view"
F = "https://drive.google.com/drive/folders/{}"

# (secao, thumbkey, nome, marca, meta, url, pasta, chips)
CARDS = [
 ("portobello","tre","Revestimento Tre Antracita","marca a confirmar","SKP · 464 KB",D.format("1f5YN6iaDV1sRcf8tidSFmYBlhzcifNGP"),"_News","novo;mover"),
 ("portobello","concret","Revestimento Concret","marca a confirmar","SKP · 78 KB",D.format("1Xv14K1UXA_ZYj7XAVPT7nDEHoUpruJlC"),"_News","novo;mover"),
 ("portobello","","Confete WH NAT 100×100","Portinari","5041209 · SKP · 13.3 MB",D.format("19gy5Dt-6YU1HJBgiQugRuYZgtvEhCQ1w"),"_News","novo;mover"),
 ("portobello","bellnavy","Azulejo Bell Navy brilhante 7,7×30,5","ColorMix · bloco de estudo","SKP · 86 KB",D.format("1GcaiOUY1V6bNXdZnRLAHKRLVVHA-Hpjx"),"_News/ColorMix","novo;estudo"),
 ("portobello","bellcream","Azulejo Bell Cream brilhante 7,7×30,5","ColorMix · bloco de estudo","SKP · 86 KB",D.format("1rl_FLQA3zISUTEK5S6Non0JgkfY03-uW"),"_News/ColorMix","novo;estudo"),
 ("portobello","lucamarino","Revestimento Luca Marino 8×31,5","Vives Cerámica · bloco de estudo","SKP · 91 KB",D.format("1hdlfKG29SuYppQ91TWZSTd0b7dj7qnvp"),"_News/ColorMix","novo;estudo"),
 ("portobello","lucanacar","Revestimento Luca Nácar 8×31,5","Vives Cerámica · bloco de estudo","SKP · 99 KB",D.format("1xs0pdfUDwa53RqBEL2cHBIUFD1yammCz"),"_News/ColorMix","novo;estudo"),
 ("portobello","","Prisma Cosmic BR 7×25","Eliane","DAE + texturas · sem .skp",F.format("18wsDqeyIYV6fmwhMQRAeewr3mV_3crLf"),"_News/Elaine","novo;mover"),
 ("portobello","","Prisma Off White MT 7×25","Eliane","8049284 · DAE + texturas · sem .skp",F.format("1QHLPbJnc7-HscAO35JP5n1-8iVBmHymG"),"_News/Elaine","novo;mover"),
 ("mobiliario","taj","Sofá Ilha Taj · módulos","marca a confirmar","SKP · 4.1 MB",D.format("1uBUFlvYc-wYUmM4JTG5WWMS8TUzu71jM"),"_News","novo;mover"),
 ("mobiliario","","Mesa Saarinen Redonda Espírito Santo","Westwing","SKP · 2.5 MB",D.format("1wMQACFLGGhQ2MUxU9ZjsSjNsda2YQA2m"),"_News","novo;mover"),
 ("mobiliario","","Poltrona Charles Eames","Mellf Móveis","SKP · 2.2 MB",D.format("1QGve55_HFF3lUCGnHNFBWIjfheLAL6rq"),"_News","novo;mover"),
 ("mobiliario","","Bloco 12","peça a identificar","SKP · 3.3 MB",D.format("1A2EOUM_wMBs_MDQTrMDKFDMwkl7-eQOM"),"_News","novo;mover"),
 ("mobiliario","","Bloco 4","peça a identificar","SKP · 18.2 MB",D.format("1dUVycCy3cfakU1HNsunz6N4K5G92yNLe"),"_News","novo;mover"),
 ("outros","persiana","Persiana de madeira imbuia 50 mm","—","SKP · 782 KB",D.format("1Uhc9VlVKX6EBjyrqNXgWFOuIML-L8iVs"),"_News","novo;mover"),
 ("outros","","Ficus Lyrata","planta · —","SKP · 8.6 MB",D.format("1Amkbj2PEWYxFd0_5jLDPHjqeLPozby-Q"),"_News","novo;mover"),
 ("outros","","Arranjo de vasos 05","—","SKP · 13.7 MB",D.format("10krwK8b73EmOEYC2MIR9PmCfyumKicNo"),"_News","novo;mover"),
 ("tapetes","","Tapete Duo Borda","Leva Oficina","SKP · 12.2 MB",D.format("16CXGvyZps8-Og2KZAOwbwMDvNlbWKbf1"),"_News","novo;mover"),
 ("tapetes","","Souks Blue · 41 fotos de referência","Botteh","imagens, sem bloco .skp",F.format("1GwUNveEXnlg7W7DgWXqx2LusHdmwhy6K"),"_News/souks-blue","novo;mover"),
]

def card(thumbs, key, name, brand, meta, url, folder, tags):
    p = os.path.join(thumbs, key + ".jpg") if key else ""
    if p and os.path.exists(p):
        src = "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()
        img = f'<img src="{src}" alt="">'
    else:
        ph = "sem prévia<br>(arquivo grande)" if "MB" in meta and float(
            re.search(r"([\d.]+) MB", meta).group(1)) > 8 else "sem prévia"
        img = f'<div class="ph"><span>SKP</span><small>{ph}</small></div>'
    chips = ""
    if "novo" in tags: chips += '<span class="chip new">novo</span>'
    if "mover" in tags: chips += '<span class="chip warn">em _News · mover</span>'
    if "estudo" in tags: chips += '<span class="chip warn">bloco de estudo</span>'
    return (f'<a class="card" href="{e(url)}"><figure class="thumb">{img}</figure>'
            f'<div class="body"><div class="name">{e(name)}</div><div class="brand">{e(brand)}</div>'
            f'<div class="meta">{e(meta)}</div><div class="foot">'
            f'<span class="folder">{e(folder)}</span>{chips}</div></div></a>')

def main(path, thumbs):
    h = open(path).read()
    for sec in dict.fromkeys(c[0] for c in CARDS):
        new = "".join(card(thumbs, *c[1:]) for c in CARDS if c[0] == sec)
        i = h.index(f'<section id="{sec}"')
        g = h.index('<div class="grid">', i) + len('<div class="grid">')
        h = h[:g] + new + h[g:]
        # atualiza a contagem no subtitulo da secao
        m = re.compile(r'(<section id="%s".*?<span class="sub">.*?· )(\d+)( peças)' % sec, re.S).search(h)
        if m:
            h = h[:m.start(2)] + str(int(m.group(2)) + sum(1 for c in CARDS if c[0] == sec)) + h[m.end(2):]
    open(path, "w").write(h)
    print("inseridos", len(CARDS))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
