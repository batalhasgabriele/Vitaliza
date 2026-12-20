"""Exporta os seis slides da v1. Requer Playwright, Edge ou Chromium local e a captura da demo."""
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'saidas/semana10'


def navegador(pw):
    try:
        return pw.chromium.launch(channel="msedge", headless=True)
    except Exception:
        return pw.chromium.launch(headless=True)


def conselho(browser):
    template = (ROOT/'src/conselho_v1.html').read_text(encoding='utf8')
    img = base64.b64encode((OUT/'previa_push.png').read_bytes()).decode()
    html = OUT/'01_Conselho.html'
    html.write_text(template.replace('{{PUSH}}', 'data:image/png;base64,'+img), encoding='utf8')
    page = browser.new_page(viewport={"width":1280,"height":775})
    page.goto(html.as_uri())
    page.locator('#next').click()
    assert page.locator("section.on footer i").inner_text().startswith("02")
    for _ in range(3):
        page.keyboard.press("ArrowRight")
    page.locator('[data-m="1"]').click()
    assert '583' in page.locator('output').inner_text()
    page.locator('[data-m="3"]').click()
    page.locator('#showEvidence').click()
    assert page.locator('#evidence').is_visible()
    assert page.locator('#evidence img').evaluate('(e)=>e.complete && e.naturalWidth>0')
    page.locator('#closeEvidence').click()
    assert not page.locator('#evidence').is_visible()
    page.emulate_media(media='print')
    assert page.locator('section').count()==6
    gaps = page.locator('section').evaluate_all("""els=>els.map(s=>Math.floor(s.querySelector('footer').getBoundingClientRect().top - s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom))""")
    print('Espaço antes dos rodapés em px', gaps)
    page.pdf(path=str(OUT/'01_Conselho.pdf'),prefer_css_page_size=True,print_background=True)
    page.close()
    assert min(gaps) >= 9


def anexos(browser):
    """Renderiza o subconjunto de Markdown usado no anexo, uma seção por página."""
    import html
    import re
    css = """@page{size:900px 1200px;margin:0}
    *{box-sizing:border-box;print-color-adjust:exact}
    body{margin:0;font:17px/1.41 'Segoe UI',Arial;color:#153835}
    section{width:900px;height:1200px;padding:43px 56px;background:#fbfaf6;position:relative;break-after:page}
    section:last-child{break-after:auto}
    header,footer{display:flex;justify-content:space-between;color:#106655;font-size:15px;letter-spacing:.45px;font-weight:650}
    footer{position:absolute;bottom:32px;left:56px;right:56px;padding-top:9px;border-top:1px solid #baccc4}
    h2{font-size:34px;letter-spacing:-1px;line-height:1.15;margin:20px 0 16px}
    h3{font-size:21px;color:#006856;margin:17px 0 8px}
    table{border-collapse:collapse;font-size:16px;line-height:1.32;width:100%;margin:12px 0}
    td,th{padding:10px 12px;text-align:left;vertical-align:top}
    td{border-bottom:1px solid #cedcd5}td:first-child{font-weight:620;width:23%;color:#11544b}
    tr:nth-child(even){background:#eaf2ed}th{background:#09433e;color:white}
    p{margin:11px 0}a{color:#006856}img{max-width:100%;height:auto;max-height:238px;display:block;border:1px solid #baccc4;border-radius:12px}
    section:nth-child(n+3) p{font-size:15.5px}section:nth-child(n+3) h3{font-size:17px}
    section:nth-child(n+3) td{padding:7px 10px;font-size:15px}
    """
    body = []
    partes=(OUT/'03_Anexos.md').read_text(encoding='utf8').split('\n## ')[1:]
    for i, parte in enumerate(partes,1):
        titulo,*linhas=parte.strip().splitlines()
        body.append(f'<section><header><span>vitaliza　/　Evidências da recomendação</span> G09　·　Semana 10</header><h2>{html.escape(titulo)}</h2>')
        tabela=False
        for raw in linhas:
            s=html.escape(raw)
            if s.startswith('|'):
                if s.startswith('|---'):continue
                tag='td' if tabela else 'th'
                if not tabela:body.append('<table>')
                tabela=True
                body.append('<tr>'+''.join(f'<{tag}>{v.strip()}</{tag}>' for v in s[1:-1].split('|'))+'</tr>')
                continue
            if tabela:body.append('</table>')
            tabela=False
            if not s:continue
            if s.startswith('### '):body.append('<h3>'+s[4:]+'</h3>')
            elif s.startswith('!['):
                nome=re.search(r'\((\w+\.png)\)',s).group(1)
                img=base64.b64encode((OUT/nome).read_bytes()).decode()
                body.append(f'<img src="data:image/png;base64,{img}">')
            else:
                s=re.sub(r'\[(.*?)\]\((https://.*?)\)',r'<a href="\2">\1</a>',s)
                body.append('<p>'+s+'</p>')
        if tabela:body.append('</table>')
        body.append(f'<footer>Plano de intervenção　 /　 Case v1　 ·　 30/09/2026 <span>{i:02} / {len(partes):02}</span></footer></section>')
    pg=browser.new_page()
    pg.set_content('<meta charset="utf-8"><style>'+css+'</style>'+''.join(body))
    gaps=pg.locator('section').evaluate_all("""els=>els.map(s=>Math.floor(s.querySelector('footer').getBoundingClientRect().top - s.querySelector('footer').previousElementSibling.getBoundingClientRect().bottom))""")
    print('Anexos, margens em px',gaps)
    pg.pdf(path=str(OUT/'03_Anexos.pdf'),prefer_css_page_size=True,print_background=True)
    pg.close()
    assert len(gaps)==len(partes) and min(gaps)>9


def main():
    with sync_playwright() as pw:
        browser = navegador(pw)
        conselho(browser)
        anexos(browser)
        browser.close()


if __name__=="__main__":
    main()
