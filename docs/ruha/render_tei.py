from pathlib import Path
import sys
import html
import xml.etree.ElementTree as ET

NS = {'t': 'http://www.tei-c.org/ns/1.0'}
XML = '{http://www.w3.org/XML/1998/namespace}'
def render(src, dst):
    root = ET.parse(src).getroot()
    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Ruha memorial</title><style>body{background:#f6f4ed;color:#152727;max-width:850px;margin:auto;padding:24px} [dir=rtl]{unicode-bidi:isolate;font-size:1.6rem;line-height:2} details{padding:12px;border-top:1px solid #b5c0b7}</style><main><h1>RŪḤĀ</h1>']
    for div in root.findall('.//t:body/t:div', NS):
        lang = div.get(XML+'lang','en')
        out.append('<section><h2>'+html.escape(div.findtext('t:head',default='',namespaces=NS))+'</h2>')
        for line in div.findall('.//t:l',NS):
            app = line.find('t:app',NS)
            if app is None:
                value = ''.join(line.itertext())
            else:
                value = (line.text or '')+app.findtext('t:lem',default='',namespaces=NS)+(app.tail or '')
            out.append('<p lang="'+html.escape(lang)+'" dir="'+('rtl' if lang in ('syr','he') else 'ltr')+'">'+html.escape(value)+'</p>')
            if app is not None:
                out.append('<details><summary>Editorial apparatus</summary><p lang="syr" dir="rtl">'+html.escape(app.findtext('t:rdg',default='',namespaces=NS))+'</p><p>'+html.escape(app.findtext('t:note',default='',namespaces=NS))+'</p></details>')
        out.append('</section>')
    Path(dst).write_text(''.join(out)+'</main></html>',encoding='utf-8')
if __name__ == '__main__':
    render(sys.argv[1],sys.argv[2])
