# 各語言聖經 → out/b_<lang>.json（與 a/bible.json 同格式）＋ bibles.pkl（給取經文用）
import sys,re,json,zlib,base64,struct,pickle,html
sys.path[:0]=['/home/claude/i18n','/home/claude/i18n/bib']
from load import sm,eb,BK
from refs import zh
import opencc,os
D='/home/claude/i18n/bib/'
KJV=[[len(c) for c in b[1]] for b in sm('BSB')]
OS='Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev'.split()
def put(B,b,c,v,t):
    C=B[b]
    while len(C)<c: C.append([])
    while len(C[c-1])<v: C[c-1].append('')
    C[c-1][v-1]=t
def osis(f,note=lambda s:s):
    t=open(D+f,encoding='utf8').read();B=[[] for _ in OS]
    for a,c,v,x in re.findall(r"<verse osisID='([A-Za-z0-9]+)\.(\d+)\.(\d+)'>(.*?)</verse>",t,re.S):
        x=re.sub(r'<note[^>]*>.*?</note>','',x,flags=re.S);x=note(x);x=re.sub(r'<[^>]+>','',x);put(B,OS.index(a),int(c),int(v),re.sub(r'\s+',' ',html.unescape(x)).strip())
    return B
cp=lambda s:''.join(bytes([ord(c)]).decode('cp1252','replace') if 0x80<=ord(c)<=0x9f else c for c in s)
B={}
B['zh-Hant']=zh()
cc=opencc.OpenCC('t2s');fixs=lambda s:cc.convert(s).replace('着','着')
B['zh-Hans']=[[[fixs(v) for v in c] for c in b] for b in B['zh-Hant']]
raw=lambda n:[b[1] for b in sm(n)]
B['en']=raw('BSB');B['ja']=raw('JapBungo');B['ko']=raw('KorRV');B['es']=raw('SpaRV');B['pt']=raw('PorBLivre');B['th']=raw('ThaiKJV');B['fil']=raw('TagAngBiblia')
# 日文：文語譯，漢字後面用《》記讀音
def ja():
    t=open(D+'jpn-bungo.osis.xml',encoding='utf8').read();R=[[] for _ in OS]
    t=re.sub(r'<verse sID="[^"]*" osisID="([^"]*)"\s*/>(.*?)<verse eID="[^"]*"\s*/>',lambda m:'<verse osisID="'+m[1]+'">'+m[2]+'</verse>',t,flags=re.S)
    for ids,x in re.findall(r"<verse osisID=[\"']([^\"']+)[\"'][^>]*>(.*?)</verse>",t,re.S):
        x=re.sub(r'<w gloss="([^"]*)">([^<]*)</w>',lambda m:m[2]+'《'+m[1]+'》' if m[1] and m[1]!=m[2] else m[2],x);x=re.sub(r'<note.*?</note>','',x,flags=re.S);x=re.sub(r'<[^>]+>','',x)
        x=re.sub(r'\s+',' ',html.unescape(x)).strip()
        for n,q in enumerate(ids.split()):
            a,c,v=q.split('.');put(R,OS.index(a),int(c),int(v),x if n==0 else '')
    return R
B['ja']=ja()
KB=raw('JapBungo');SPN=[0,0]   # 沒有讀音的同一譯本：補上面缺的十幾節
for i,b in enumerate(KB):
    for j,c in enumerate(b):
        C=B['ja'][i][j]
        while len(C)<len(c): C.append('')
        for k,v in enumerate(c):
            if not C[k] and v and v!='[なし]': C[k]=v
            C[k]=C[k].replace('`','').replace('\\','').replace('行](ゆき)}','行《ゆき》')
            # 斷開處照沒有讀音的那份：振假名那份在詞中間多了空格
            if v and ' ' in C[k]+v:
                p=re.sub('《[^》]*》','',C[k])
                if p.replace(' ','')==v.replace(' ',''):
                    q=C[k].replace(' ','');o='';x=0;d=0
                    for ch in q:
                        if ch=='《': d=1
                        if not d:
                            if x<len(v) and v[x]==' ': o+=' ';x+=1
                            x+=1
                        o+=ch
                        if ch=='》': d=0
                    C[k]=o;SPN[0]+=1
                else:
                    SPN[1]+=1;C[k]=re.sub('(?<=》) (?=[\u4e00-\u9fff]《)','',C[k])
for b in B['ja'][39:]:   # 新約有標點，句中不該有空格
    for c in b:
        for k,v in enumerate(c): c[k]=v.replace(' ','')
B['vi']=[[[v.replace('Ð','Đ') for v in c] for c in b] for b in raw('Viet')]
B['de']=osis('deu-luther1912.osis.xml')
def patch(l,src,L):
    E=dict(eb(src))
    for b,c,v in L: B[l][BK.index(b)][c-1][v-1]=E[b][c-1][v-1]
patch('de','deu-deu1912',[('GEN',2,13),('EXO',3,14),('JOS',14,3),('JOS',14,10),('JOS',15,10),('JDG',11,29),('JDG',18,19),('ISA',13,18),('NAM',3,15),('REV',2,10)])
def sub(l,b,c,v,x,y):
    C=B[l][BK.index(b)][c-1];assert x in C[v-1],(l,b,c,v,C[v-1]);C[v-1]=C[v-1].replace(x,y)
sub('de','MRK',16,6,'er ist nicht hier','er ist auferstanden und ist nicht hier')   # die-bibel.de 的 LU12 有這幾個字，數位檔漏了
for b_,c_,v_,x_,y_ in [('EXO',20,12,'Lande, daß dir','Lande, das dir'),('EXO',20,8,'daß Du ihn','daß du ihn'),('1KI',14,15,'Lande, daß er','Lande, das er'),('JHN',6,51,'Brot, daß ich','Brot, das ich'),('REV',13,2,'Tier, daß ich','Tier, das ich'),('DEU',4,8,'Gesetz, daß ich','Gesetz, das ich'),('JOS',15,13,'die Stadt Arba','die Stadt des Arba'),('REV',9,4,'nicht beschädigen','nicht beschädigten')]: sub('de',b_,c_,v_,x_,y_)
for b_,c_,v_,x_,y_ in [('GEN',43,25,'bis das Joseph','bis daß Joseph'),('NUM',6,5,'bis das die Zeit','bis daß die Zeit'),('EZK',24,11,'auf das er','auf daß er'),('MAT',17,9,'bis das des','bis daß des'),('LUK',1,4,'auf das du','auf daß du'),('LUK',22,46,'auf das ihr','auf daß ihr'),('JHN',18,28,'auf das sie','auf daß sie')]: sub('de',b_,c_,v_,x_,y_)
sub('de','PSA',141,2,'dir Taugen','dir taugen');sub('de','PSA',119,105,'meine Fußes','meines Fußes');sub('de','PSA',121,1,'Bergen von','Bergen, von')
def herr():
    import difflib
    from load import eb as _e
    T={};n=0
    for r,t in zip(open(D+'vref.txt'),open(D+'deu-deu1912.txt',encoding='utf8')):
        k=r.split()[0]
        if k in BK:T.setdefault(k,[]).extend(re.findall(r'[^\W\d_]+',t))
    for i,k in enumerate(BK):
        A=[];pos=[]
        for ci,ch in enumerate(B['de'][i]):
            for vi,v in enumerate(ch):
                for m in re.finditer(r'[^\W\d_]+',v):A.append(m[0]);pos.append((ci,vi,m.start(),m.end()))
        Z=T[k];lo=0;ch_={}
        s=difflib.SequenceMatcher(None,[x.lower() for x in A],[x.lower() for x in Z],autojunk=False) if len(A)<9000 else None
        if s: blocks=s.get_matching_blocks()
        else:
            import subprocess
            open('/tmp/a_.txt','w').write('\n'.join(x.lower() for x in A)+'\n');open('/tmp/z_.txt','w').write('\n'.join(x.lower() for x in Z)+'\n')
            d=subprocess.run(['diff','/tmp/a_.txt','/tmp/z_.txt'],capture_output=True,text=True).stdout;blocks=[];ia=iz=0
            for m in re.finditer(r'^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$',d,re.M):
                a1,a2,o,z1,z2=int(m[1]),int(m[2] or m[1]),m[3],int(m[4]),int(m[5] or m[4])
                ea=a1 if o=='a' else a1-1;blocks.append((ia,iz,ea-ia));ia=a2;iz=z2 if o!='d' else z1
            blocks.append((ia,iz,min(len(A)-ia,len(Z)-iz)))
        for a0,z0,L in blocks:
            for q in range(L):
                x,y=A[a0+q],Z[z0+q]
                if x!=y and x.upper()==y.upper() and x.upper() in('HERR','HERRN'):
                    ci,vi,p,e=pos[a0+q];ch_.setdefault((ci,vi),[]).append((p,e,y));n+=1
        for (ci,vi),L in ch_.items():
            v=B['de'][i][ci][vi]
            for p,e,y in sorted(L,reverse=True):v=v[:p]+y+v[e:]
            B['de'][i][ci][vi]=v
    print('Herr/HERR',n)
herr()
B['de'][18][85][13]=B['de'][18][85][13].replace(' (Sela.)','')
B['de']=[[[re.sub(r'\s+([,.;:!?])',r'\1',re.sub(r'\s+',' ',v)).strip() for v in c] for c in b] for b in B['de']]
B['it']=[[[cp(v) for v in c] for c in b] for b in osis('ita-riveduta.osis.xml')]
sub('it','EXO',20,7,'non terra per','non terrà per')
# 法文：檔案照英文分節，括號裡是塞貢本自己的節數，改回原本的分法
def fr():
    K=osis('fren.xml');R=[[] for _ in OS];bad=0
    for b,X in enumerate(K):
        for c,Y in enumerate(X):
            for v,t in enumerate(Y):
                P=re.split(r'\((\d+):(\d+)\)\s*',t)
                if BK[b]=='LEV' and c==5 and v==1: put(R,b,5,21,t);continue
                if len(P)==1: put(R,b,c+1,v+1,t) if not (len(R[b])>c and len(R[b][c])>v and R[b][c][v]) else R[b][c].__setitem__(v,R[b][c][v]+' '+t)
                else:
                    if P[0].strip(): put(R,b,c+1,v+1,P[0].strip())
                    for i in range(1,len(P),3):
                        cc_,vv,s=int(P[i]),int(P[i+1]),P[i+2].strip()
                        old=R[b][cc_-1][vv-1] if len(R[b])>=cc_ and len(R[b][cc_-1])>=vv else ''
                        put(R,b,cc_,vv,(old+' '+s).strip())
    return [[[re.sub(r"(?<=\w)'",'’',v).replace(' -Pause.',' Pause.') for v in c] for c in b] for b in R]
B['fr']=fr()
patch('fr','fra-fraLSG',[('EXO',11,10),('EXO',28,28),('DEU',28,56),('JOS',15,5),('2CH',36,5),('EZK',48,17),('JHN',16,19)])
# 越南文：原檔有幾十節編碼壞了，用 eBible 的同一譯本補
VOK=set("aàáảãạăằắẳẵặâầấẩẫậbcdđeèéẻẽẹêềếểễệghiìíỉĩịklmnoòóỏõọôồốổỗộơờớởỡợpqrstuùúủũụưừứửữựvxyỳýỷỹỵjfwzï .,;:!?()-–—‘’“”\"'…0123456789")
def frbest():
    E=dict(eb('fra-fraLSG'));n=0;norm=lambda t:re.sub(r'\W+',' ',t.lower().replace('œ','oe')).split()
    for i,b in enumerate(B['fr']):
        X=E.get(BK[i],[])
        for j,c in enumerate(b):
            for k,v in enumerate(c):
                e=X[j][k] if j<len(X) and k<len(X[j]) else ''
                if e and v:
                    a,z=norm(v),norm(e)
                    if len(set(a)&set(z))>=.8*max(len(set(a)),len(set(z))) and abs(len(a)-len(z))<=max(3,.12*len(a)): c[k]=e;n+=1;continue
                c[k]=v.replace('oeu','œu').replace('Oeu','Œu').replace('oeil','œil').replace('Oeil','Œil')
    return n
FRN=frbest()
B['fr']=[[[re.sub(r'(?<![A-Za-z])([Tt])out[ -]Puisant',r'\1out-Puissant',v).replace('oeu','œu').replace('Oeu','Œu').replace('oeil','œil').replace('Oeil','Œil') for v in c] for c in b] for b in B['fr']]
B['fr']=[[[re.sub(r'([,;])(?=[A-Za-zÀ-ÿ])',r'\1 ',v) for v in c] for c in b] for b in B['fr']]
VN={}
for x,m in (('A',{'á':'Ấ','à':'Ầ','å':'Ẩ','ã':'Ẫ','ä':'Ậ','â':'Â','ê':'Ă','é':'Ắ','è':'Ằ','ú':'Ẳ','ü':'Ẵ','ë':'Ặ','ù':'Á','ø':'À','û':'Ả','õ':'Ã','ï':'Ạ'}),('E',{'á':'Ế','à':'Ề','å':'Ể','ã':'Ễ','ä':'Ệ','â':'Ê','ù':'É','ø':'È','û':'Ẻ','õ':'Ẽ','ï':'Ẹ'}),('O',{'á':'Ố','à':'Ồ','å':'Ổ','ã':'Ỗ','ä':'Ộ','â':'Ô','ù':'Ó','ø':'Ò','û':'Ỏ','õ':'Õ','ï':'Ọ'}),('U',{'ù':'Ú','ø':'Ù','û':'Ủ','õ':'Ũ','ï':'Ụ'})):
    for k,v in m.items(): VN[x+k]=v
vfix=lambda t:re.sub(r'\s+',' ',re.sub(r'\(\d+[-:]\d+\)','',re.sub('[AEOU][áàåãäâêéèúüëùøûõï]',lambda m:VN.get(m[0],m[0]),t))).strip()
def vi():
    E=eb('vie-vie1934');n=0;L=[]
    for i,x in enumerate(B['vi']):
        for j,c in enumerate(x):
            for k,t in enumerate(c):
                e=E[i][1][j][k] if j<len(E[i][1]) and k<len(E[i][1][j]) else ''
                if e and set(vfix(e).lower())-VOK: e=''
                c[k]=re.sub(r'\s*\b\d+(?:-|: )\d+\s*',' ',vfix(e or t)).strip()
                if not e: n+=1
                if set(c[k].lower())-VOK or re.search(r'\d',c[k]): L.append((BK[i],j+1,k+1,bool(e),c[k]))
    return n,L
VIFIX=vi()
# 俄文：正典 66 卷，照新教次序
RW='Genesis;Exodus;Leviticus;Numbers;Deuteronomy;Joshua;Judges;Ruth;I Samuel;II Samuel;I Kings;II Kings;I Chronicles;II Chronicles;Ezra;Nehemiah;Esther;Job;Psalms;Proverbs;Ecclesiastes;Song of Solomon;Isaiah;Jeremiah;Lamentations;Ezekiel;Daniel;Hosea;Joel;Amos;Obadiah;Jonah;Micah;Nahum;Habakkuk;Zephaniah;Haggai;Zechariah;Malachi;Matthew;Mark;Luke;John;Acts;Romans;I Corinthians;II Corinthians;Galatians;Ephesians;Philippians;Colossians;I Thessalonians;II Thessalonians;I Timothy;II Timothy;Titus;Philemon;Hebrews;James;I Peter;II Peter;I John;II John;III John;Jude;Revelation of John'.split(';')
def ru():
    M={b[0]:b[1] for b in sm('RusSynodal')};R=[M[w] for w in RW]
    d=R[BK.index('DAN')];d[2]=d[2][:23]+d[2][90:];del d[12:]
    del R[BK.index('PSA')][150:]
    for c in R[BK.index('EST')]:
        for k,t in enumerate(c): c[k]=re.sub(r'\s+',' ',re.sub(r'\[[^\]]{70,}\]','',t)).strip()
    return [[[re.sub(r'<[^>]*>','',v) for v in c] for c in b] for b in R]
B['ru']=ru()
B['pt']=[[[re.sub(r'([,;:!?.])(?=[A-Za-zÀ-ú“])',r'\1 ',re.sub(r'(?<=\w)\((?=\w)',' (',v)) for v in c] for c in b] for b in B['pt']]
def clean():
    ja=B['ja']
    for i,x in enumerate(ja):
        for c in x:
            for k,t in enumerate(c):
                if t in('[なし]','なし','(なし)','（なし）'): c[k]=''
    for x in B['it']:
        for c in x:
            for k,t in enumerate(c):
                if '}' in t: c[k]=t.replace('}','')
    for b in B.values():
        for x in b:
            for c in x:
                while c and not c[-1]: c.pop()
clean()
OM=set('MAT17:21 MAT18:11 MAT23:14 MRK7:16 MRK9:44 MRK9:46 MRK11:26 MRK15:28 LUK17:36 LUK23:17 JHN5:4 ACT8:37 ACT15:34 ACT24:7 ACT28:29 ROM16:24'.split())
for b in B.values():
    for q in OM:
        k,(c,v)=q[:3],map(int,q[3:].split(':'));C=b[BK.index(k)][c-1]
        if len(C)>=v and not C[v-1]: C[v-1]='—'
if __name__=='__main__':
    print('ja',SPN);print('fr',FRN);print('vi',VIFIX[0],len(VIFIX[1]),VIFIX[1][:12])
    for l,b in B.items():
        n=sum(len(c) for x in b for c in x);e=[(BK[i],j+1,k+1) for i,x in enumerate(b) for j,c in enumerate(x) for k,v in enumerate(c) if not v]
        d=[(BK[i],j+1,len(c),KJV[i][j] if j<len(KJV[i]) else None) for i,x in enumerate(b) for j,c in enumerate(x) if j>=len(KJV[i]) or len(c)!=KJV[i][j]]
        print(l,'v',n,'empty',len(e),e[:24],'| differs',len(d),d[:6]);
        odd=set(c for x in b for ch in x for v in ch for c in v if ord(c)<32 or 0x7f<=ord(c)<=0x9f or c in '<>&{}[]|');print('   odd chars',odd)

    # 輸出：u32 標頭長度＋JSON，zlib，base64
    os.makedirs('/home/claude/i18n/out',exist_ok=True)
    for l,b in B.items():
        if l=='zh-Hant': continue
        h=json.dumps({'b':b},ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
        z=zlib.compress(struct.pack('<I',len(h))+h,9);f='/home/claude/i18n/out/b_'+l+'.json';json.dump({'z':base64.b64encode(z).decode()},open(f,'w'));print(l,os.path.getsize(f)//1024,'KB')
    pickle.dump(B,open('/home/claude/i18n/bibles.pkl','wb'))
