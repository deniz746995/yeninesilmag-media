#!/usr/bin/env python3
"""yeninesilmag kart üretici: 1080x1350 Instagram kartı (PNG).

Kullanım:
  python3 kart.py --etiket "SON DAKİKA" --baslik "Başlık" --stil foto --foto foto.jpg --cikti kart.png
Stiller: foto (başlık üstte, foto altta), tamfoto (foto arkada, italik başlık), yazi (sadece italik serif), metin (fotoğrafsız kalın başlık + alt metin), slayt (carousel için tam fotoğraf + küçük @yeninesilmag)
Etiketler: SON DAKİKA, MAGAZİN, VİRAL, İNFLUENCER, NOSTALJİ, SENCE?, AŞK DOSYASI, DİZİ, BUNU BİLİYOR MUYDUN?
"""
import argparse, base64, html, mimetypes, os, subprocess, tempfile

HESAP = "@yeninesilmag"
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FONT_CSS = os.path.join(FONT_DIR, "fonts.css")

ETIKET_RENK = {  # (etiket zemini, etiket yazı, kart zemini)
    "SON DAKİKA": ("#fde3e3", "#e0141e", "#fbf3ea"),
    "MAGAZİN": ("#f6ead9", "#2a1d12", "#fbf3ea"),
    "VİRAL": ("#fbd9e3", "#d2195a", "#fbf3ea"),
    "İNFLUENCER": ("#f8c9d8", "#c2185b", "#fbdbe5"),
    "NOSTALJİ": ("#f6ead9", "#2a1d12", "#fbf3ea"),
    "SENCE?": ("#cfe6fb", "#1565c0", "#dfeefb"),
    "AŞK DOSYASI": ("#fbd9e3", "#d2195a", "#fbdbe5"),
    "DİZİ": ("#e5dcfb", "#5b35c5", "#fbf3ea"),
    "BUNU BİLİYOR MUYDUN?": ("#fbefc2", "#6b4e00", "#fbf3ea"),
}


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def build_html(etiket, baslik, stil, foto, alt, odak="center 25%"):
    tag_bg, tag_fg, card_bg = ETIKET_RENK.get(etiket, ETIKET_RENK["MAGAZİN"])
    css_fonts = open(FONT_CSS).read().replace("{FONTDIR}", "file://" + FONT_DIR) if os.path.exists(FONT_CSS) else ""
    e, b, a = html.escape(etiket), html.escape(baslik), html.escape(alt or "")
    dot = '<span class="dot"></span>' if etiket == "SON DAKİKA" else ""
    img = data_uri(foto) if foto else ""
    if stil == "tamfoto":
        body = f"""<div class="card full" style="background-image:url('{img}')">
          <div class="shade"></div><div class="tag">{e}{dot}</div>
          <div class="bottom"><div class="serif white">{b}</div><div class="acc white">{HESAP}</div></div></div>"""
    elif stil == "slayt":
        body = f"""<div class="card full" style="background-image:url('{img}');justify-content:flex-end">
          <div class="bottom"><span class="pill">{HESAP}</span></div></div>"""
    elif stil == "yazi":
        body = f"""<div class="card" style="background:{card_bg}"><div class="tag">{e}{dot}</div>
          <div class="serif big">{b}</div><div class="rule"></div>
          {f'<div class="sub">{a}</div>' if a else ''}<div class="acc">{HESAP}</div></div>"""
    elif stil == "metin":
        body = f"""<div class="card" style="background:{card_bg}"><div class="tag">{e}{dot}</div>
          <div class="sans huge">{b}</div>{f'<div class="sub big2">{a}</div>' if a else ''}
          <div class="rule"></div><div class="acc">{HESAP}</div></div>"""
    else:
        body = f"""<div class="card" style="background:{card_bg}"><div class="tag">{e}{dot}</div>
          <div class="sans">{b}</div>{f'<div class="sub">{a}</div>' if a else ''}
          <div class="acc">{HESAP}</div>
          <div class="photo" style="background-image:url('{img}')"></div></div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css_fonts}
    *{{margin:0;padding:0;box-sizing:border-box}}
    html,body{{width:1080px;height:1350px;background:#fff}}
    .card{{width:1080px;height:1350px;padding:80px 80px 70px;display:flex;flex-direction:column;position:relative;overflow:hidden}}
    .tag{{align-self:flex-start;background:{tag_bg};color:{tag_fg};font:800 40px Inter,sans-serif;letter-spacing:1px;
         padding:14px 30px;border-radius:18px;display:flex;align-items:center;gap:16px;position:relative;z-index:2}}
    .dot{{width:30px;height:30px;border-radius:50%;background:#e0141e;display:inline-block}}
    .sans{{font:800 104px/1.04 Inter,sans-serif;color:#141414;margin-top:48px;letter-spacing:-2px}}
    .serif{{font:italic 500 124px/1.04 'Playfair Display',serif;color:#141414;letter-spacing:-2px}}
    .big{{margin-top:auto;margin-bottom:0}}
    .huge{{font-size:118px;margin-top:auto}} .big2{{font-size:46px;margin-top:40px}}
    .rule{{width:200px;height:4px;background:#141414;margin:70px 0 40px}}
    .sub{{font:600 38px/1.3 Inter,sans-serif;color:#444;margin-top:24px}}
    .acc{{font:600 36px Inter,sans-serif;color:#333;margin-top:28px}}
    .photo{{flex:1;margin-top:44px;border-radius:44px;background-size:cover;background-position:{odak}}}
    .full{{background-size:cover;background-position:{odak};justify-content:space-between}}
    .shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 45%,rgba(40,0,10,.75) 100%)}}
    .bottom{{position:relative;z-index:2}} .pill{{background:rgba(251,243,234,.92);color:#141414;font:600 34px Inter,sans-serif;padding:12px 26px;border-radius:16px}} .white{{color:#fff}}
    </style></head><body>{body}</body></html>"""


def render(html_str, out):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "k.html")
        open(p, "w", encoding="utf-8").write(html_str)
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--allow-file-access-from-files", "--virtual-time-budget=3000",
                        "--window-size=1080,1350", f"--screenshot={os.path.abspath(out)}", f"file://{p}"],
                       check=True, capture_output=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--etiket", default="MAGAZİN")
    ap.add_argument("--baslik", default="")
    ap.add_argument("--alt", default="")
    ap.add_argument("--stil", choices=["foto", "tamfoto", "yazi", "metin", "slayt"], default="foto")
    ap.add_argument("--foto")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--odak", default="center 25%", help="fotoğraf odağı, CSS background-position (ör. '20% 30%')")
    a = ap.parse_args()
    render(build_html(a.etiket, a.baslik, a.stil, a.foto, a.alt, a.odak), a.cikti)
    print(a.cikti)
