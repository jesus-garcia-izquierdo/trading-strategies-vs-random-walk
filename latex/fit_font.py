
"""Finds, page by page, the largest font size with which the text fits.  Usage: python fit_font.py apuntes_y_pruebas 11.6"""
import subprocess,re,sys
d=sys.argv[1];mx=float(sys.argv[2]);mn=9.3;a=f'sizes_{d}.tex';n=open(d+'.tex').read().count(r'\begin{tres}')
import os
# start from the sizes already saved, if there are any
old=dict(re.findall(r'\\tam\{(\d+)\}\{([\d.]+)\}',open(a).read())) if os.path.exists(a) else {}
sz={k:float(old.get(str(k),mx)) for k in range(1,n+1)}
for it in range(16):
    open(a,'w').write('\n'.join(r'\tam{%d}{%.2f}'%x for x in sz.items())+'\n')
    for _ in range(2):subprocess.run(['xelatex','-interaction=nonstopmode',d+'.tex'],capture_output=True)
    aux=open(d+'.aux',errors='ignore').read();pg=dict(re.findall(r'\\newlabel\{((?:ini|fin)\d+)\}\{\{[^}]*\}\{(\d+)\}',aux))
    log=open(d+'.log',errors='ignore').read();bad=set()
    for m in re.finditer(r'Overfull \\vbox \(([\d.]+)pt too high\)',log):
        if float(m[1])>2:
            q=re.search(r'\[(\d+)[\]\s]',log[m.end():]);bad.add(q[1] if q else '')
    low=[k for k in sz if (pg[f'ini{k}']!=pg[f'fin{k}'] or pg[f'ini{k}'] in bad) and sz[k]>mn]
    print(it,len(low),low,flush=True)
    if not low:break
    for k in low:sz[k]=max(mn,sz[k]-(.4 if pg[f'ini{k}']!=pg[f'fin{k}'] else .15))

def too_low():
    """Pages where some text goes below the footer (LaTeX does not always warn about it)."""
    out=set();h=subprocess.run(['pdftotext','-bbox',d+'.pdf','-'],capture_output=True,text=True).stdout
    for i,p in enumerate(h.split('<page ')[1:],1):
        y=[float(v) for v in re.findall(r'yMax="([\d.]+)"',p)]
        foot=[float(v) for v in re.findall(r'yMin="([\d.]+)"[^>]*>https://github.com/jesus',p)][-1:]
        if foot and any(foot[0]+1<v and v<foot[0]+3 or v>foot[0]+14 for v in y) :out.add(str(i))
        elif foot and sum(foot[0]-1<v for v in y)>9:out.add(str(i))
    return out
for it in range(12):
    aux=open(d+'.aux',errors='ignore').read();pg=dict(re.findall(r'\\newlabel\{((?:ini|fin)\d+)\}\{\{[^}]*\}\{(\d+)\}',aux))
    b=too_low();low=[k for k in sz if pg[f'ini{k}'] in b and sz[k]>9]
    print('footer',low,flush=True)
    if not low:break
    for k in low:sz[k]-=.15
    open(a,'w').write('\n'.join(r'\tam{%d}{%.2f}'%x for x in sz.items())+'\n')
    for _ in range(2):subprocess.run(['xelatex','-interaction=nonstopmode',d+'.tex'],capture_output=True)
print(sz)
