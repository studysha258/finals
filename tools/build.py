"""Generate the public Pages site from the six single-file checklists (Python 3.9+)."""
import argparse
import base64
import datetime
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "docs"
COURSES = [
    ("os", "操作系统", "虚拟内存 · 线程同步 · 文件系统"),
    ("db", "数据库系统", "关系代数 · SQL · 数据库设计"),
    ("ml", "机器学习", "参数估计 · 模型优化 · 强化学习"),
    ("embedded", "嵌入式系统", "ARM · NEON 向量化 · 矩阵乘法"),
    ("bio", "生物信息学", "功能注释 · 通路分析 · 多组学"),
    ("marx", "马原", "哲学 · 政治经济学 · 科学社会主义"),
]

def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError("清单结构有变化，请检查 " + old[:70])
    return s.replace(old, new, 1)

def picture_urls(s, assets):
    # File names remain constant across edits. The query changes only when the image does.
    start = s.index('photoData=') + len('photoData=')
    photos, used = json.JSONDecoder().raw_decode(s[start:])
    public = {}
    for key, uri in photos.items():
        assert re.fullmatch(r'[a-zA-Z0-9_-]+', key)
        prefix, encoded = uri.split(",", 1)
        ext = {"data:image/webp;base64":"webp", "data:image/jpeg;base64":"jpg"}[prefix]
        b = base64.b64decode(encoded, validate=True)
        filename = f"ml-images/{key}.{ext}"
        assets[filename] = b
        public[key] = filename + "?v=" + digest(b)
    return s[:start] + json.dumps(public, separators=(",",":")) + s[start+used:]

def online_refs(slug, s, assets):
    # Preserve page numbers and sources without linking to private course files.
    if slug == "db":
        begin, end = s.index("const slidesDir="), s.index("function pill(",s.index("const slidesDir="))
        s = s[:begin] + """function refs(r){
 return '<div class="source">课件出处　'+esc(r.src)+'</div>'
}
""" + s[end:]
        s = once(s, 'const slideFiles=Object.values(files).flat();', '')
        begin = s.index("+(printing?'':'　<a class=\"slideLink\"")
        end = s.index("+'</div>';", begin)
        s = s[:begin] + s[end:]
    elif slug == "bio":
        begin = s.index("function refs(")
        end = s.index("function pill(",begin)
        s = s[:begin]+r"""function refs(r){
 const fn=r.file||sources[r.ch];
 return '<div class="source"><span title="'+esc(fn)+'">课件出处　'+esc(fn.replace(/\.pdf$/i,''))+' · '+esc(r.src)+'</span></div>'
}
"""+s[end:]
    elif slug == "ml":
        s = picture_urls(s, assets)
        begin = s.index("function fileURL(")
        s = s[:begin] + s[s.index("\n", begin)+1:]
        s = once(s, """'<a href="'+fileURL(key)+'" target="_blank" rel="noopener" title="'+esc(sourceFiles[key][0])+'">'+title+'</a>'""",
                 """'<span title="'+esc(sourceFiles[key][1])+'">'+title+'</span>'""")
        s = once(s, """'<a class="miniLink" href="'+fileURL(sourcePick.key)+'" target="_blank" rel="noopener">打开课件 ↗</a>'""", "''")
        s = once(s, """<a href="'+fileURL(key)+'" title="'+esc(path)+'" target="_blank" rel="noopener">PPT ↗</a>""", "")
        s = once(s, "可按课件筛选考点，也可点 PPT 打开本机文件。", "选择一份课件可查看对应考点，原图见复习课件和板书。")
    if any(t in s for t in ["slideUrl(", "fileURL(", "href=\"'+encodeURI(fn)", "file:///", "打开课件 ↗", "打开本机文件"]):
        raise ValueError(f"{slug} 仍包含本地文件链接")
    return s

def add_home(s, name):
    # Keep each course's own #list tab and its storage keys intact.
    a = s.index('<a class="brand"')
    b = s.index('</a>', a) + 4
    mark = f"""<a class="brand home-link" href="./index.html" aria-label="返回全部课程" title="返回全部课程">
<span class="home-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12H4m7 7-7-7 7-7"/></svg></span>
<span><small>全部课程</small>{name}</span></a>"""
    s = s[:a]+mark+s[b:]
    return once(s, "</head>", """<style>
.top a.home-link{flex:none;gap:9px;text-decoration:none}
.top a.home-link .home-icon{display:grid;place-items:center;width:33px;height:33px;border-radius:10px;background:var(--soft);color:var(--green,var(--red))}
.top a.home-link .home-icon svg{height:19px;width:19px}
.top a.home-link small{margin:0 11px 0 0;padding:0 11px 0 0;border-left:0;border-right:1px solid var(--line);font-size:14px;color:var(--green,var(--red));font-weight:600}
.top a.home-link:hover .home-icon{color:white;background:var(--green,var(--red))}
.source span{overflow-wrap:anywhere}
@media screen{.relbox>div,.subs>div{min-width:0}.subs .sq{overflow-wrap:anywhere}}
@media(max-width:1110px){.top a.home-link small{display:none}.top a.home-link{gap:6px}}
@media(max-width:490px){.top a.home-link .home-icon{width:29px;height:29px}.top a.home-link{font-size:16px}}
</style></head>""")

def optional_chapters(s):
    # A chapter with only supplemental items must also open after a reload.
    s = once(s, "let chapter=S.last||1,level=1,",
             """const hasCore=c=>data.some(r=>r.ch===c&&r.level===1);
let chapter=chs.includes(S.last)?S.last:1,level=hasCore(chapter)?1:0,""")
    s = once(s, "function goChapter(c){chapter=c;", "function goChapter(c){chapter=c;if(c&&!hasCore(c))level=0;")
    s = once(s, "level=+e.target.dataset.l;renderList()",
             "level=+e.target.dataset.l;if(level&&chapter&&!hasCore(chapter))chapter=0;renderList()")
    s = once(s, "opening.add(data.find(r=>r.ch===chapter&&r.level===1).id);",
             "const first=data.find(r=>r.ch===chapter&&(!level||r.level===1));if(first)opening.add(first.id);")
    s = once(s, "const group=data.filter(r=>r.level===1),n=", "const group=data.filter(r=>!level||r.level===1),n=")
    s = once(s, "+group.length+' 个核心要点';", "+group.length+(level?' 个核心要点':' 个要点');")
    s = once(s, "let a=data.filter(r=>(!c||c===r.ch)&&r.level===1);",
             "let a=data.filter(r=>(!c||c===r.ch)&&(!level||(c&&!hasCore(c))||r.level===1));")
    return s

def item_ids(slug, s):
    raw = s.split("const data=",1)[1]
    if slug == "embedded":
        rows = re.findall(r'\{ch:\d+,tag:',raw.split('data.forEach((r,i)',1)[0])
        return ["d"+str(i) for i in range(len(rows))]
    if slug == "bio":
        raw = raw.split("];",1)[0].rstrip().rstrip(",") + "]"
    rows = json.JSONDecoder().raw_decode(raw)[0]
    counts, ids = {}, []
    for row in rows:
        ch = row["ch"]
        ids.append(str(row.get("id",f"{ch}-{counts.get(ch,0)}")))
        counts[ch] = counts.get(ch,0) + 1
    return ids

def digest(b):
    return hashlib.sha256(b).hexdigest()[:12]

def build(folder):
    template = Path(__file__).with_name('home.html').read_text(encoding='utf-8')
    assets, cards, courses = {}, [], {}
    for slug, name, topics in COURSES:
        file = folder / (name+"期末知识清单.html")
        s = file.read_text(encoding='utf-8-sig')
        date = datetime.datetime.fromtimestamp(file.stat().st_mtime, datetime.timezone(datetime.timedelta(hours=8))).date()
        key = re.search(r"const (?:storeKey|KEY)='([.\w-]+)'",s)[1]
        ids = item_ids(slug, s)
        if not ids or len(ids)!=len(set(ids)) or any(not re.fullmatch(r'[-\w]+',i) for i in ids):
            raise ValueError(f"{slug} 请核对知识点编号")
        s = online_refs(slug, s, assets)
        # Newer standalone pages already handle chapters outside the selected level.
        if slug == "embedded" and "function rangeFor(" not in s:
            s = optional_chapters(s)
        page = re.sub(r"(?m)^[ \t]+$", "", add_home(s, name)).encode("utf-8")
        assets[slug+".html"] = page
        courses[slug] = dict(date=str(date), key=key, ids=ids)
        cards.append(f"""<a class="course {slug}" data-course="{slug}" href="{slug}.html?v={digest(page)}">
  <span class="symbol"><svg aria-hidden="true" viewBox="0 0 32 32"><use href="#i-{slug}"/></svg></span>
  <h2>{name}</h2>
  <svg class="arrow" aria-hidden="true" viewBox="0 0 24 24"><use href="#i-next"/></svg>
  <p>{topics}</p>
  <div class="detail"><span class="amount">{len(ids)} 个知识点</span><time datetime="{date}">{date.month} 月 {date.day} 日更新</time></div>
</a>""")
        print(slug, len(ids), date, len(page))
    assert len({r["key"] for r in courses.values()})==len(courses)
    latest = max(c["date"] for c in courses.values())
    home = once(template, "@@CARDS@@", "\n".join(cards))
    home = once(home, "@@INFO@@", json.dumps(courses, separators=(",",":")))
    home = once(home, "@@COUNT@@", str(sum(len(c['ids']) for c in courses.values())))
    home = once(home, "@@LATEST@@", latest.replace('-', '.'))
    assets["index.html"] = home.encode("utf-8")
    assets[".nojekyll"] = b""
    for name, contents in assets.items():
        dest = WEB / name
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists() or dest.read_bytes()!=contents:
            dest.write_bytes(contents)
    old = [p.name for p in (WEB/"ml-images").iterdir() if p.is_file() and p.relative_to(WEB).as_posix() not in assets]
    if old:
        raise ValueError("请检查已不再引用的图片 " + repr(old))
    print("Generated",len(cards),"courses and",len(assets)-len(cards)-2,"images")

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?",type=Path,default=ROOT.parent,help="包含六个原始 HTML 的文件夹")
    build(parser.parse_args().source.resolve())
