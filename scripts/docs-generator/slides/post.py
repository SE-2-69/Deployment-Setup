import os,re,sys,glob
d=sys.argv[1]
ct=open(f'{d}/[Content_Types].xml').read()
removed=0
for rel in glob.glob(f'{d}/ppt/notesSlides/_rels/*.rels'):
    t=open(rel).read()
    m=re.search(r'Target="\.\./slides/(slide\d+\.xml)"',t)
    if m and not os.path.exists(f'{d}/ppt/slides/{m.group(1)}'):
        name=os.path.basename(rel)[:-5]
        os.remove(rel); os.remove(f'{d}/ppt/notesSlides/{name}')
        ct=re.sub(r'<Override PartName="/ppt/notesSlides/%s"[^>]*/>'%re.escape(name),'',ct); removed+=1
open(f'{d}/[Content_Types].xml','w').write(ct)
print('removed notes',removed)
pr=f'{d}/ppt/_rels/presentation.xml.rels'
t=open(pr).read()
pres=open(f'{d}/ppt/presentation.xml').read()
def keep(m):
    tgt=m.group(0); rid=re.search(r'Id="([^"]+)"',tgt).group(1)
    tm=re.search(r'Target="([^"]+)"',tgt).group(1)
    if 'notesSlides/' in tm and not os.path.exists(f'{d}/ppt/{tm}'):
        assert f'"{rid}"' not in pres, rid
        return ''
    return tgt
t=re.sub(r'<Relationship [^>]*/>',keep,t)
open(pr,'w').write(t)
# use the regular family name + bold flag (installable Google font), drop subset embedded fonts
for f in glob.glob(f'{d}/ppt/slides/slide*.xml'):
    t=open(f).read()
    if 'Noto Sans Thai Bold' in t:
        open(f,'w').write(t.replace('typeface="Noto Sans Thai Bold"','typeface="Noto Sans Thai"'))
p=f'{d}/ppt/presentation.xml'; t=open(p).read()
rids=re.findall(r'<p:regular r:id="([^"]+)"/>',t)
t=re.sub(r'<p:embeddedFontLst>.*?</p:embeddedFontLst>','',t,flags=re.S)
t=re.sub(r'\s(saveSubsetFonts|embedTrueTypeFonts)="[^"]*"','',t)
open(p,'w').write(t)
t=open(pr).read()
for rid in rids:
    m=re.search(r'<Relationship Id="%s"[^>]*Target="([^"]+)"[^>]*/>'%rid,t)
    if m:
        t=t.replace(m.group(0),'')
        fp=f'{d}/ppt/{m.group(1)}'
        if os.path.exists(fp): os.remove(fp)
open(pr,'w').write(t)
print('fonts removed',len(rids))
