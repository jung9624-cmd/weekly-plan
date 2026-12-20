#!/usr/bin/env python3
"""전국 지사판(jisa/) 만들기: 의성군위지사 운영판 index.html을 그대로 두고 변환본을 jisa/index.html로 만든다.

  python3 tools/build_jisa.py

차이점
- 서버 주소 고정값 없음 → 첫 실행 때 '지사 키'(Apps Script 배포 ID 또는 /exec 주소) 입력, ?key= 링크로 자동 연결
- 지사명·시작 주는 지사 서버('설정' 탭)에서 받음. 부서 행 구성도 서버 기준(기존과 같음)
- 저장 공간(localStorage) 키 앞에 'n.'을 붙여 같은 휴대폰의 의성군위지사판과 섞이지 않게 함
- 의성·군위 전용 값(하천 지구, 음성 교정 지명, 시작 주 2027-01-04, 첫 주 예시 자료) 제거
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'index.html').read_text(encoding='utf-8')
s = src
VER = 'v.2027.1.1'
APP = '주간회의'


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'변환 실패({n}곳): {old[:80]!r}')
    s = s.replace(old, new)


def sub(pat, new, count=1, flags=0):
    global s
    s2, n = re.subn(pat, lambda m: new, s, flags=flags)
    if n != count:
        sys.exit(f'변환 실패({n}곳): {pat[:80]!r}')
    s = s2


# 1) 제목·경로
rep('<title>의성군위지사 주간회의</title>', f'<title>{APP}</title>')
rep('<link rel="manifest" href="manifest.json">\n<link rel="icon" href="icon.svg">',
    '<link rel="manifest" href="manifest.json">\n<link rel="icon" href="../icon.svg">')
rep('<h1 id="title">의성군위지사 주간회의</h1>', f'<h1 id="title">{APP}</h1>')
rep("$('title').textContent='의성군위지사 주간회의';",
    "{const t=(cfg.office?cfg.office+' ':'')+'주간회의'+(cfg.api?'':' (체험)');$('title').textContent=t;document.title=t}")
rep("await loadJS('vendor/html2canvas.min.js');await loadJS('vendor/jspdf.umd.min.js');",
    "await loadJS('../vendor/html2canvas.min.js');await loadJS('../vendor/jspdf.umd.min.js');")

# 2) 저장 공간 분리
rep("const LS={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};",
    "const LS={get(k,d){try{const v=localStorage.getItem('n.'+k);return v?JSON.parse(v):d}catch(e){return d}},set(k,v){try{localStorage.setItem('n.'+k,JSON.stringify(v))}catch(e){}}};")
s = s.replace("localStorage.removeItem('wp.", "localStorage.removeItem('n.wp.")
s = s.replace("localStorage.getItem(LS)", "localStorage.getItem('n.'+LS)").replace("localStorage.setItem(LS,", "localStorage.setItem('n.'+LS,")

# 3) 기본 행(체험 모드용)·서버 주소 → 지사 키
rep("{id:'d4',name:'군위지부',type:'부서'},", "{id:'d4',name:'○○지부',type:'부서'},")
sub(r"/\* 서버 주소 기본값:[^\n]*\nconst DEFAULT_API='[^']*';\n",
    "/* 전국 지사판: 서버 주소를 박아 두지 않음. 지사 담당자가 발급한 '지사 키'로 연결 */\nconst DEFAULT_API='';\n"
    "const GUIDE_URL='guide.pdf';\n"
    "function keyToUrl(k){k=String(k||'').trim();const m=k.match(/https:\\/\\/script\\.google\\.com\\/(?:a\\/macros\\/[\\w.-]+|macros)\\/s\\/([\\w-]{20,})\\/exec/);if(m)return m[0];"
    "const q=k.match(/[?&]key=([\\w-]+)/);if(q)k=q[1];return /^[\\w-]{30,}$/.test(k)?'https://script.google.com/macros/s/'+k+'/exec':''}\n"
    "const urlToKey=u=>(String(u||'').match(/\\/s\\/([\\w-]+)\\/exec/)||[])[1]||'';\n")
rep("{const q=new URLSearchParams(location.search).get('server');if(q&&/^https:\\/\\/script\\.google\\.com\\/macros\\/s\\/[\\w-]+\\/exec$/.test(q)){cfg.api=q;LS.set('wp.cfg',cfg)}}",
    "/* 연결 링크(?key=지사키): 다른 지사 키면 이 휴대폰 자료(캐시·관리자 권한)를 비우고 새 지사로 */\n"
    "{const p=new URLSearchParams(location.search),u=keyToUrl(p.get('key')||p.get('server')||'');if(u&&u!==cfg.api){wipeLocal();cfg={api:u,title:'주간 업무계획',rows:DEF_ROWS,adminPin:''};LS.set('wp.cfg',cfg)}}\n"
    "function wipeLocal(){Object.keys(localStorage).filter(k=>k.startsWith('n.wp.')&&k!=='n.wp.voiceFix').forEach(k=>localStorage.removeItem(k))}")
rep("const START_WEEK='2027-01-04'; // 주간업무계획 시작 주(사용자 결정 12-19)",
    "const START_WEEK=cfg.start||''; // 지사 서버 '설정' 탭 '시작 주(월요일, 선택)'")
rep("return toast('주간업무계획은 2027. 1. 4.(월) 주부터 시작합니다.')",
    "return toast('이 지사 주간업무계획은 '+START_WEEK.replace(/-/g,'. ').replace(/^(\\d+)\\. 0?(\\d+)\\. 0?(\\d+)$/,'$1. $2. $3.')+'(월) 주부터 시작합니다.')")

# 4) 서버 설정 받기(지사명·시작 주)
rep("if(c.status==='fulfilled'){const v=c.value;cfg.rows=v.rows;if(v.holidays)cfg.holidays=v.holidays;cfg.push=v.push||null;if(v.title)cfg.title=v.title;LS.set('wp.cfg',cfg)}",
    "if(c.status==='fulfilled'){const v=c.value,st=cfg.start||'';cfg.rows=v.rows;if(v.holidays)cfg.holidays=v.holidays;cfg.push=v.push||null;if(v.title)cfg.title=v.title;cfg.office=v.office||'';cfg.start=v.start||'';LS.set('wp.cfg',cfg);if(cfg.start!==st)return location.reload()}")
rep("if(cfg.api){try{const c=await remote.config();cfg.rows=c.rows;cfg.push=c.push||null;if(c.title)cfg.title=c.title;toast('서버에 연결했습니다.')}",
    "if(cfg.api){try{const c=await remote.config();cfg.rows=c.rows;cfg.push=c.push||null;if(c.title)cfg.title=c.title;cfg.office=c.office||'';cfg.start=c.start||'';toast((cfg.office||'지사')+' 서버에 연결했습니다.')}")
rep("cfg.api=$('api').value.trim();", "{const raw=$('api').value.trim();cfg.api=keyToUrl(raw);if(raw&&!cfg.api)return toast('지사 키 형식이 맞지 않습니다.')}")
rep("$('api').value=cfg.api;", "$('api').value=urlToKey(cfg.api)||cfg.api;")
rep('<label for="api">서버 주소(Google Apps Script 웹앱 URL)</label>\n    <input id="api" placeholder="https://script.google.com/macros/s/.../exec">',
    '<label for="api">지사 키(또는 Apps Script 웹앱 주소)</label>\n    <input id="api" placeholder="AKfycb… 또는 https://script.google.com/macros/s/.../exec" autocomplete="off">\n'
    '    <div class="btns" style="margin-top:6px"><button class="btn" id="shareKey">🔗 직원용 연결 링크 보내기</button></div>')
rep('<p class="note">비워 두면 이 기기에만 저장되는 체험 모드로 동작합니다. 서버를 연결하면 모든 부서가 같은 자료를 봅니다.</p>',
    '<p class="note">지사 키 = 지사 구글 시트 서버(Apps Script 웹 앱) 배포 ID. 비워 두면 이 기기에만 저장되는 체험 모드입니다.</p>')

# 5) 농지은행 부서가 없는 지사는 농지은행 탭 숨김
rep("function render(){$('cfgTab').hidden=!isOwner();",
    "function render(){$('cfgTab').hidden=!isOwner();{const f=depts().some(r=>/농지은행/.test(r.name));document.querySelector('nav [data-v=\"farm\"]').hidden=!f;if(!f&&state.view==='farm')state.view='write'}")

# 6) 의성·군위 전용 값 제거
sub(r"const RIV_DEF='[^']*';", "const RIV_DEF=''; // 지사별 하천 지구는 [설정]에서 입력")
sub(r'var XLSX_SEED=\{.*?\};\n', 'var XLSX_SEED={};\n', flags=re.S)
rep("[/농지\\s+은행/g,'농지은행'],[/의성\\s*군\\s*위\\s*지사/g,'의성군위지사'],", "[/농지\\s+은행/g,'농지은행'],")
rep("    [/(군위|구니|군의|구위)\\s*지부/g,'군위지부'],[/(군위|구니|군의)\\s*군/g,'군위군'],[/의성\\s+군/g,'의성군'],\n", "")
rep("    [/(위천|위 천)\\s*팔등/g,'위천 팔등'],[/팔등\\s*교/g,'팔등교'],[/낙단\\s*보/g,'낙단보'],[/낙동\\s+강/g,'낙동강'],\n",
    "    [/낙동\\s+강/g,'낙동강'],\n")
rep("|군위|의성|", "|")
s = s.replace("|위천|낙동강|팔등|단북|신하", "|낙동강")

rep("' · 낙단보상 수위 − 지구 하상고');return L}", "' · 관측소 수위 − 지구 하상고');return L}")
s = s.replace('예) 구니 지부=군위지부', '예) 농지 은행 관리부=농지은행관리부')
# 7) 하단 버전·지사 변경
rep('<footer class="foot"><span id="ver">의성군위지사 주간회의 · 앱 버전 v.2027.1.1</span>',
    f'<footer class="foot"><span id="ver">주간회의 전국 지사판 · 앱 버전 {VER}</span><br><button class="link" id="chgKey" style="font-size:12px">지사 연결 변경</button> · <a href="guide.pdf" target="_blank" rel="noopener" style="font-size:12px">사용 안내</a>')

# 8) 첫 실행: 지사 키 입력 화면
GATE_CSS = """
#keyGate{position:fixed;inset:0;z-index:50;background:#f4f7fb;overflow:auto;display:flex;align-items:flex-start;justify-content:center;padding:28px 16px}
[hidden]{display:none!important}
#keyGate .kg{width:100%;max-width:440px;background:#fff;border:1px solid #d6dee8;border-radius:16px;padding:22px 18px 18px;box-shadow:0 6px 24px #0b4ea214}
#keyGate .kgTop{display:flex;align-items:center;gap:10px;margin-bottom:6px}
#keyGate .kgTop img{width:44px;height:44px;border-radius:10px}
#keyGate h2{margin:0;font-size:20px;color:#0b4ea2}
#keyGate input{font-size:15px}
#keyGate .kgSteps{margin:10px 0 4px;padding-left:20px;font-size:14px;color:#33475b;line-height:1.6}
#keyGate .kgMsg{min-height:20px;font-size:14px;margin-top:8px}
#keyGate .kgMsg.e{color:#c0392b}
#keyGate .kgFoot{display:flex;justify-content:space-between;margin-top:14px;font-size:13px}
"""
rep('</style>\n</head>', GATE_CSS + '</style>\n</head>')
GATE_HTML = """<div id="keyGate" hidden>
  <div class="kg">
    <div class="kgTop"><img src="../icon-192.png" alt=""><div><h2>주간회의 · 지사 연결</h2><div class="note" style="margin:2px 0 0">전국 지사판 · 처음 한 번만</div></div></div>
    <ol class="kgSteps"><li>우리 지사 <b>취합 담당자</b>에게 받은 <b>지사 키</b>를 붙여넣기</li><li><b>[연결하기]</b> → 우리 지사 이름이 나오면 완료</li></ol>
    <p class="note" style="margin-top:0">카톡으로 받은 <b>연결 링크</b>를 눌렀다면 키가 자동으로 들어갑니다.</p>
    <label for="kgKey">지사 키</label>
    <input id="kgKey" placeholder="AKfycb… 로 시작하는 키 (또는 웹 앱 주소)" autocomplete="off" autocapitalize="off" spellcheck="false">
    <div class="btns"><button class="btn p" id="kgGo" style="flex:1">연결하기</button></div>
    <div class="kgMsg" id="kgMsg" role="status"></div>
    <div class="kgFoot"><a href="guide.pdf" target="_blank" rel="noopener">키 발급·사용 안내(PDF)</a><button class="link" id="kgDemo">키 없이 체험해 보기</button></div>
  </div>
</div>
"""
rep('<div id="print"></div>', GATE_HTML + '<div id="print"></div>')
GATE_JS = """/* ---------- 전국 지사판: 지사 키 연결 ---------- */
function showGate(v){$('keyGate').hidden=false;$('kgKey').value=v||'';$('kgMsg').textContent='';$('kgMsg').className='kgMsg'}
$('kgGo').addEventListener('click',async()=>{const raw=$('kgKey').value,u=keyToUrl(raw),msg=$('kgMsg'),b=$('kgGo');
  if(!u){msg.className='kgMsg e';msg.textContent=raw.trim()?'키 형식이 맞지 않습니다. 받은 키 전체를 그대로 붙여넣으세요.':'지사 키를 넣으세요.';return}
  b.disabled=true;msg.className='kgMsg';msg.textContent='연결 확인 중…';
  try{const r=await fetch(u,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify({action:'config'})});const j=await r.json();if(!j.ok)throw new Error(j.error||'서버 오류');
    if(u!==cfg.api)wipeLocal();cfg={api:u,title:j.title||'주간 업무계획',rows:j.rows,adminPin:'',office:j.office||'',start:j.start||'',holidays:j.holidays||[],push:j.push||null};LS.set('wp.cfg',cfg);LS.set('wp.demo',0);
    msg.textContent='✅ '+(j.office||'지사')+' 서버에 연결했습니다.';setTimeout(()=>location.replace(location.pathname+'?key='+encodeURIComponent(urlToKey(u)||'')),700)}
  catch(e){msg.className='kgMsg e';msg.textContent='연결 실패: '+(/Failed to fetch|NetworkError|JSON/.test(e.message)?'키가 틀렸거나 서버가 \\'모든 사용자\\'로 배포되지 않았습니다.':e.message)}
  finally{b.disabled=false}});
$('kgDemo').addEventListener('click',()=>{LS.set('wp.demo',1);$('keyGate').hidden=true;loadWeek()});
$('chgKey').addEventListener('click',()=>{if(cfg.api&&!confirm('다른 지사 키로 바꿀까요?\\n(이 휴대폰에 받아 둔 자료와 관리자 권한이 지워집니다. 서버 자료는 그대로입니다)'))return;showGate('')});
$('shareKey').addEventListener('click',async()=>{const k=urlToKey(cfg.api);if(!k)return toast('먼저 지사 키를 저장하세요.');
  const link=location.origin+location.pathname+'?key='+k,t=`[${cfg.office||'우리 지사'} 주간회의 앱]\\n아래 링크를 눌러 열고, '홈 화면에 추가'하세요.\\n${link}`;
  try{if(navigator.share)return await navigator.share({title:'주간회의 앱 연결',text:t})}catch(e){if(e.name==='AbortError')return}
  await copyText(t);toast('연결 링크를 복사했습니다. 카톡방에 붙여넣으세요.')});
"""
rep('/* ---------- 시작 ---------- */', GATE_JS + '/* ---------- 시작 ---------- */')
rep("(async()=>{if(!cfg.api){loadWeek();return}",
    "(async()=>{if(!cfg.api){if(!LS.get('wp.demo',0))showGate('');loadWeek();return}")

# 9) 버전 5번 탭 안내: 체험 모드에선 이미 관리자
assert 'copyText' in s, 'copyText 없음'
assert '의성' not in re.sub(r'var SAMPLE_WEEK=.*?\n</script>', '', s, flags=re.S).replace('FARM_SAMPLE', ''), \
    [l[:120] for l in s.split('\n') if '의성' in l and 'SAMPLE' not in l][:5]

out = ROOT / 'jisa' / 'index.html'
out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding='utf-8')
print('jisa/index.html', len(s), 'bytes')
