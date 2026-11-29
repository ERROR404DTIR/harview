import argparse, csv, html, json, sys
from pathlib import Path
from urllib.parse import urlsplit
SENSITIVE={'authorization','proxy-authorization','cookie','set-cookie','x-api-key'}
def load_entries(path):
    data=json.loads(Path(path).read_text(encoding='utf-8'))
    entries=data.get('log',{}).get('entries')
    if not isinstance(entries,list): raise ValueError('HAR file must contain log.entries as an array.')
    rows=[]
    for i,e in enumerate(entries):
        req=e.get('request') or {}; res=e.get('response') or {}; url=str(req.get('url',''))
        u=urlsplit(url); content=res.get('content') or {}; sizes=e.get('timings') or {}
        rows.append({'index':i+1,'method':str(req.get('method','?')),'host':u.hostname or '(invalid URL)','path':u.path or '/',
          'status':int(res.get('status') or 0),'mime':str(content.get('mimeType','')).split(';',1)[0],
          'bytes':int(content.get('size') or res.get('bodySize') or 0),'duration_ms':round(float(e.get('time') or 0),2)})
    return rows

def summarize(rows):
    hosts={}; statuses={}; total=0
    for r in rows:
        hosts[r['host']]=hosts.get(r['host'],0)+1; key=str(r['status']//100)+'xx' if r['status'] else 'unknown'; statuses[key]=statuses.get(key,0)+1; total+=r['bytes']
    return {'requests':len(rows),'bytes':total,'hosts':dict(sorted(hosts.items(),key=lambda x:(-x[1],x[0]))),'status_classes':dict(sorted(statuses.items())),'slowest':sorted(rows,key=lambda x:-x['duration_ms'])[:10]}

def write_html(rows,summary,path):
    body=''.join(f"<tr><td>{r['index']}</td><td>{html.escape(r['method'])}</td><td>{html.escape(r['host'])}</td><td>{html.escape(r['path'])}</td><td>{r['status']}</td><td>{html.escape(r['mime'])}</td><td>{r['bytes']}</td><td>{r['duration_ms']}</td></tr>" for r in rows)
    doc=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>HAR report</title><style>body{{font:15px system-ui;margin:2rem;background:#101827;color:#e6edf7}}table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{padding:8px;border-bottom:1px solid #34445c;text-align:left}}.stats{{display:flex;gap:1rem;flex-wrap:wrap}}.stats b{{background:#1d2b40;padding:1rem;border-radius:12px}}</style><h1>HAR request report</h1><p>Generated locally. Authorization and cookie headers are not exported.</p><div class="stats"><b>{summary['requests']} requests</b><b>{summary['bytes']} response bytes</b><b>{len(summary['hosts'])} hosts</b></div><table><thead><tr><th>#</th><th>Method</th><th>Host</th><th>Path</th><th>Status</th><th>MIME</th><th>Bytes</th><th>ms</th></tr></thead><tbody>{body}</tbody></table></html>"""
    Path(path).write_text(doc,encoding='utf-8')

def main(argv=None):
    ap=argparse.ArgumentParser(description='Summarize HAR files locally; query strings and sensitive headers are omitted.')
    ap.add_argument('har',nargs='?'); ap.add_argument('--html',dest='html_out'); ap.add_argument('--csv'); ap.add_argument('--json',action='store_true'); ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args(argv)
    if a.self_test:
        import unittest; r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests')); return 0 if r.wasSuccessful() else 1
    if not a.har: ap.error('provide a HAR file')
    try: rows=load_entries(a.har); summary=summarize(rows)
    except (OSError,ValueError,json.JSONDecodeError) as e: print(f'error: {e}',file=sys.stderr); return 2
    if a.json: print(json.dumps({'summary':summary,'requests':rows},indent=2))
    else: print(f"{summary['requests']} requests · {summary['bytes']} bytes · {len(summary['hosts'])} hosts")
    if a.csv:
        with open(a.csv,'w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['index','method','host','path','status','mime','bytes','duration_ms']); w.writeheader(); w.writerows(rows)
    if a.html_out: write_html(rows,summary,a.html_out)
    return 0
if __name__=='__main__': raise SystemExit(main())
