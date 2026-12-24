"""Export the reproducible lab archive and four standalone data figures."""
import argparse
from collections import Counter
from html import escape
import json
from backend.app.data import ROOT
from backend.app.investigation import investigation

INK, BLUE, TEAL, AMBER = '#142f4d', '#2864a9', '#007d74', '#ac501b'


class Figure:
    def __init__(self, title, height):
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {height}" '
                      f'width="960" height="{height}" role="img"><title>{escape(title)}</title>',
                      '<rect width="100%" height="100%" rx="10" fill="#f5f8fc"/>',
                      '<g font-family="Segoe UI, Microsoft YaHei, sans-serif">']
        self.text(26, 39, title, size=22, bold=True)

    def text(self, x, y, text, anchor='start', color=INK, size=16, bold=False):
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" '
                          f'fill="{color}" text-anchor="{anchor}">{escape(str(text))}</text>')

    def bar(self, x, y, width, height, color, opacity=1):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
                          f'rx="2" fill="{color}" opacity="{opacity}"/>')

    def write(self, path):
        path.write_text('\n'.join(self.parts + ['</g></svg>','']), encoding='utf8')


def rhythm(data, index):
    f = Figure('01    每日首报时刻与接收方', 306)
    for minute in (0,30,60,90):
        y = 219 - 1.55*minute
        f.text(80,y+5,f'{8+minute//60:02}:{minute%60:02}','end')
        f.bar(93,y,842,1,'#c9d8e9')
    f.text(26,249,'10 月')
    for i,day in enumerate(data['days']):
        row=index[day['first']]
        h,m=map(int,row['timestamp'][11:16].split(':'))
        x=122+60*i
        y=219-1.55*((h-8)*60+m)
        color={'Sam':TEAL,'The Intern':BLUE,'Mako':AMBER}[row['receiver']]
        f.bar(x-1,y,2,219-y,color,.55)
        f.bar(x-6,y-6,12,12,color)
        f.text(x,y-13,f'{h:02}:{m:02}','middle',color,14,True)
        f.text(x,249,day['date'][-2:],'middle')
    for x,color,caption in [(98,BLUE,'The Lookout → The Intern'),(396,TEAL,'The Lookout → Sam'),(655,AMBER,'Paackland Harbor → Mako')]:
        f.bar(x,275,12,12,color)
        f.text(x+21,287,caption)
    return f


def groups(data):
    f=Figure('02    群内通信的主主题分布（条）', 348)
    headings=['旅游与船只','设备与支付','会面与协调','安保与队伍','环境与封闭','许可与审批']
    for i,title in enumerate(headings):
        f.text(276+i*107,83,title,'middle')
    f.text(902,83,'合计','middle')
    for j,(group,name) in enumerate(zip(data['groups'],['Mako 与运输团队','议会与保护组织','Mrs. Money 与联络人','Clepper 与 Miranda'],strict=True)):
        counts=list(map(len,group['topics']))
        y=96+49*j
        f.text(26,y+27,name)
        for i,n in enumerate(counts):
            x=276+i*107
            top=n==max(counts)
            f.bar(x-51,y,102,44,TEAL if top else BLUE,1 if top else .06+.9*n/sum(counts))
            f.text(x,y+28,n,'middle','white' if top else INK,18,top)
        f.text(902,y+28,sum(counts),'middle',INK,18,True)
    f.text(26,324,'绿色标出各群最高频主题，蓝色深浅表示群内占比。跨群通信单列：%d 条。' % sum(len(d['bridges']) for d in data['days']))
    return f


def chain(data,index):
    f=Figure('03    货箱照片：哪些身份映射接上了信息路径？', 351)
    case=data['cases'][0]
    for i,n in enumerate(case['ids']):
        x=274+i*198
        row=index[n]
        f.text(x,82,f"#{n}   {row['timestamp'][11:16]}",'middle',BLUE,17,True)
        f.text(x,111,f"{row['sender']} → {row['receiver']}",'middle',INK,15)
    for j,v in enumerate(case['variants']):
        y=151+j*46
        f.text(26,y+6,['原始端点','Sam ↔ Intern','Kelly ↔ Lookout','两组同时映射'][v['mask']])
        for i,ok in enumerate(v['links']):
            x=274+i*198
            if ok:
                for k in range(11):
                    f.bar(x+k*18+4,y-3,12,6,TEAL)
            else:
                f.text(x+99,y+5,'断开','middle','#5d7089',14)
        for i in range(4):
            f.bar(267+i*198,y-7,14,14,BLUE)
        f.text(936,y+5,f"{v['connected']}/3",'end',TEAL,17,True)
    f.text(26,329,'绿色虚线：在该身份假设下，前一条通信的接收者与后一条的发送者对应同一人。')
    return f


def nadia(data,index):
    f=Figure('04    Nadia 的直接通信与关键行动（条）', 385)
    sent=Counter(r['date'] for r in index.values() if r['sender']=='Nadia Conti')
    received=Counter(r['date'] for r in index.values() if r['receiver']=='Nadia Conti' and r['sender']!='Nadia Conti')
    for x,color,text in [(728,BLUE,'发出'),(824,TEAL,'收到')]:
        f.bar(x,26,12,12,color)
        f.text(x+22,38,text)
    f.bar(80,231,850,1,'#afc5de')
    for i,d in enumerate(data['days']):
        date=d['date']
        x=112+60*i
        a,b=sent[date],received[date]
        for n,y,color in [(a,231-a*17,BLUE),(b,231-(a+b)*17,TEAL)]:
            if n:
                f.bar(x-19,y,38,17*n,color)
                f.text(x,y+17*n/2+5,n,'middle','white',14,True)
        f.text(x,254,date[-2:],'middle')
    f.text(26,254,'10 月')
    for i,(n,action) in enumerate([(331,'要求销毁文件'),(529,'提出双倍报酬'),(795,'要求转移设备'),(943,'收到照明审批请求')]):
        row=index[n]
        x=132+230*i
        f.text(x,311,f"{row['timestamp'][5:16]}   #{n}",'middle',BLUE,16,True)
        f.text(x,345,action,'middle',INK,18,True)
    return f


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figures', nargs='+', type=int, choices=range(1,5), default=[1,2,3,4])
    args=parser.parse_args()
    data=json.loads(investigation().body)
    index={int(r['id'].split('_')[-1]):r for r in data['rows']}
    out=ROOT/'work'/'study'
    out.mkdir(exist_ok=True, parents=True)
    (out/'investigation.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    figures=ROOT/'docs'/'investigation'
    for number in args.figures:
        fig={1:lambda:rhythm(data,index),2:lambda:groups(data),3:lambda:chain(data,index),4:lambda:nadia(data,index)}[number]()
        fig.write(figures/f'q{number}.svg')
    print(out/'investigation.json',len(index),'messages; figures:',args.figures)
