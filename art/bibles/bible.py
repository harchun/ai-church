import re,json
x=open('cuv.xml',encoding='utf8').read();d=json.load(open('chiun.json'))['books'];out=[];P=re.compile(r'[\s，。、；：？！「」『』（）〔〕()．·…—\-“”‘’]')
N='創世記 出埃及記 利未記 民數記 申命記 約書亞記 士師記 路得記 撒母耳記上 撒母耳記下 列王紀上 列王紀下 歷代志上 歷代志下 以斯拉記 尼希米記 以斯帖記 約伯記 詩篇 箴言 傳道書 雅歌 以賽亞書 耶利米書 耶利米哀歌 以西結書 但以理書 何西阿書 約珥書 阿摩司書 俄巴底亞書 約拿書 彌迦書 那鴻書 哈巴谷書 西番雅書 哈該書 撒迦利亞書 瑪拉基書 馬太福音 馬可福音 路加福音 約翰福音 使徒行傳 羅馬書 哥林多前書 哥林多後書 加拉太書 以弗所書 腓立比書 歌羅西書 帖撒羅尼迦前書 帖撒羅尼迦後書 提摩太前書 提摩太後書 提多書 腓利門書 希伯來書 雅各書 彼得前書 彼得後書 約翰一書 約翰二書 約翰三書 猶大書 啟示錄'.split()
bk=re.findall(r'<book id="(\w+)">(.*?)</book>',x,re.S);print(len(bk),len(N));tot=0;diff=[];tags=set();multi=[]
for bi,(i,b) in enumerate(bk):
    C=[]
    for c in re.split(r'<c id="\d+"\s*/>',b)[1:]:
        V=[]
        for m in re.finditer(r'<v id="([^"]+)"\s*/>(.*?)(?=<v id=|$)',c,re.S):
            t=m[2];tags|=set(re.findall(r'<(\w+)',t));t=re.sub(r'<[^>]+>','',t);t=re.sub(r'\s+','',t)
            if m[1]!=str(len(V)+1): multi.append((i,len(C)+1,m[1],len(V)+1))
            while m[1].isdigit() and len(V)+1<int(m[1]): V.append('')
            V.append(t)
        C.append(V);tot+=len(V)
    out.append(C)
    D=d[bi]['chapters']
    if len(D)!=len(C): print('chapters',i,len(C),len(D))
    for ci,(a,e) in enumerate(zip(C,D)):
        for vi in range(max(len(a),len(e['verses']))):
            p=P.sub('',a[vi]) if vi<len(a) else None;q=P.sub('',e['verses'][vi]['text']) if vi<len(e['verses']) else None
            if p is None or q is None or abs(len(p)-len(q))>4: diff.append((i,ci+1,vi+1,p,q))
print('verses',tot,'empty',sum(not v for b in out for c in b for v in c),tags,multi[:8],len(multi));print('length differences',len(diff))
for q in diff[:14]: print(q)
json.dump(out,open('bible_raw.json','w'),ensure_ascii=False);json.dump(diff,open('bdiff.json','w'),ensure_ascii=False);json.dump(N,open('bn.json','w'),ensure_ascii=False)
