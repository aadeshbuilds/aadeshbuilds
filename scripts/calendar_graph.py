from pathlib import Path
import os,json,urllib.request
from datetime import date,timedelta
def fetch():
    query='''{user(login:"aadeshbuilds"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=query)).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as response:
        result=json.load(response)
    if result.get('errors'): raise ValueError(result['errors'])
    return result['data']['user']['contributionsCollection']['contributionCalendar']

def render(calendar):
    days=[(date.fromisoformat(d['date']),d['contributionCount']) for w in calendar['weeks'] for d in w['contributionDays']]
    total=calendar['totalContributions']
    if not 360<=len(days)<=371 or any(type(n)!=int or n<0 or d!=days[0][0]+timedelta(days=i) for i,(d,n) in enumerate(days)) or sum(n for d,n in days)!=total:
        raise ValueError('Incomplete or inconsistent calendar')
    start=days[0][0]-timedelta(days=(days[0][0].weekday()+1)%7)
    peak=max(12,max(n for d,n in days))
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 218"><rect width="800" height="218" fill="#0c1023" rx="14"/>',f'<g font-family="sans-serif" fill="#cdd8ff"><text x="28" y="32" font-size="19">{total:,} contributions</text><text x="28" y="51" font-size="12">{days[0][0]:%d %b %Y} – {days[-1][0]:%d %b %Y}</text>']
    colors=['#293650','#6597f7','#919fff','#beb8ff','#e8deff']
    for d,n in sorted(days,key=lambda pair: -(pair[0]-start).days%7,reverse=True):
        w,j=divmod((d-start).days,7)
        x=78+13*w-8*j
        y=182-.62*w-5*j
        h=2+58*n/peak
        c=colors[min(4,n.bit_length())]
        parts.append(f'<g fill="{c}" transform="translate({x} {y:.2f})"><title>{d} · {n}</title><path d="M0 0l6 3 6 -3v-{h:.2f}l-6 -3 -6 3Z"/><path fill="#080c25" opacity=".46" d="M0 0l6 3v-{h:.2f}l-6 -3Z"/><path fill="#080c25" opacity=".25" d="M6 3l6 -3v-{h:.2f}l-6 3Z"/></g>')
        if d.day==1 and 1<w<51: parts.append(f'<text x="{78+13*w}" y="206" font-size="11">{d:%b}</text>')
    return ''.join(parts)+'</g></svg>'
if __name__=='__main__':
    Path('assets/contributions-3d.svg').write_text(render(fetch()),encoding='utf8')
