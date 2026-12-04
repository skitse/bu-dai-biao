"""GPT-6.2 与 6.0 / 6.1 / Claude 的词频对比，6.2 按 2026-11-11（装 gpt-nodefense 那天）分前后。
用法：
    python3 -I evidence/tools/extract_corpus.py /tmp/corpus.json
    python3 -I evidence/tools/compare_62.py /tmp/corpus.json '尚未|||不代表|||收据'
"""
import json,glob,os,re,collections,sys
def cjk(s): return len(re.findall(r'[一-鿿]',s))
def strip(t):
    t=re.sub(r'```.*?```','',t,flags=re.S); return re.sub(r'`[^`]*`','',t)
out=collections.defaultdict(dict)
files=glob.glob(os.path.expanduser('~/.codex/sessions/**/*.jsonl'),recursive=True)+glob.glob(os.path.expanduser('~/.codex/archived_sessions/**/*.jsonl'),recursive=True)
for f in files:
    m=re.search(r'(\d{4})[/-](\d{2})[/-](\d{2})',f); day=''.join(m.groups()) if m else '0'
    model=None
    for line in open(f,errors='ignore'):
        try:d=json.loads(line)
        except:continue
        p=d.get('payload') or {}
        if d.get('type')=='turn_context' and isinstance(p,dict) and p.get('model'): model=p['model']
        if d.get('type')=='response_item' and isinstance(p,dict) and p.get('type')=='message' and p.get('role')=='assistant':
            t=strip(''.join(c.get('text','') for c in p.get('content',[]) if isinstance(c,dict)))
            if cjk(t)>20 and model:
                g=model+('-pre' if day<'20261111' else '-post') if model.startswith('gpt-6.2') else model
                out[g][t]=1
cc=json.load(open(sys.argv[1]))
out['claude']={strip(x):1 for k in cc if k.startswith('cc:claude') for x in cc[k]}
pats=sys.argv[2].split('|||')
T={g:'\n'.join(v) for g,v in out.items()}
N={g:cjk(t) for g,t in T.items()}
gs=[g for g in ['gpt-6-luna','gpt-6-astra','gpt-6.1-terra','gpt-6.1-sol','gpt-6.2-astra-pre','gpt-6.2-sol-pre','gpt-6.2-astra-post','gpt-6.2-sol-post','claude'] if g in T]
print('pattern\t'+'\t'.join(f'{g}({N[g]/1e4:.1f}w)' for g in gs))
for p in pats:
    print(p+'\t'+'\t'.join('%.1f'%(len(re.findall(p,T[g]))/N[g]*1e5) for g in gs))
# sentence negation share
neg=r'不|没|别|未|无需|并非|非'
for g in gs:
    ss=[s for s in re.split(r'[。！？\n；]',T[g]) if cjk(s)>=4]
    print(g,'neg-sentence %.0f%%'%(100*sum(bool(re.search(neg,s)) for s in ss)/len(ss)), 'n=',len(ss))
