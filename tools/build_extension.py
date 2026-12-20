"""index.html(웹앱 원본) → 엣지/크롬 확장프로그램(MV3) 폴더·zip.
MV3는 인라인 <script>를 막으므로 스크립트를 js/*.js 파일로 빼냄. 사용: python3 build_ext.py <저장소> <출력폴더>"""
import sys,re,os,shutil,json,zipfile
src,out=sys.argv[1],sys.argv[2]
VER='2027.1.1'
if os.path.exists(out):shutil.rmtree(out)
os.makedirs(out+'/js');shutil.copytree(src+'/vendor',out+'/vendor')
for f in ['icon.svg','icon-192.png','icon-512.png','privacy.html']:shutil.copy(src+'/'+f,out+'/'+f)
h=open(src+'/index.html',encoding='utf-8').read()
n=[0]
def ext(m):
    n[0]+=1;name=f'js/app{n[0]}.js'
    open(out+'/'+name,'w',encoding='utf-8').write(m.group(1));return f'<script src="{name}"></script>'
h=re.sub(r'<script>(.*?)</script>',ext,h,flags=re.S)
h=h.replace('<link rel="manifest" href="manifest.json">\n','')
assert '<script>' not in h
open(out+'/index.html','w',encoding='utf-8').write(h)
from PIL import Image
im=Image.open(src+'/icon-512.png').convert('RGBA')
for s in (16,32,48,128):im.resize((s,s),Image.LANCZOS).save(f'{out}/icon-{s}.png')
open(out+'/bg.js','w',encoding='utf-8').write("""// 도구모음 아이콘을 누르면 앱 화면을 새 탭으로 열기(이미 열려 있으면 그 탭으로)
chrome.action.onClicked.addListener(async()=>{const url=chrome.runtime.getURL('index.html');
  const [t]=await chrome.tabs.query({url});if(t){chrome.tabs.update(t.id,{active:true});chrome.windows.update(t.windowId,{focused:true})}else chrome.tabs.create({url})});
chrome.runtime.onInstalled.addListener(d=>{if(d.reason==='install')chrome.tabs.create({url:chrome.runtime.getURL('index.html')})});
""")
man={"manifest_version":3,"name":"지사 주간회의 취합","short_name":"주간회의","version":VER,
 "description":"부서별 주간업무계획 작성·취합, 엑셀·PDF 출력. 인터넷 없이(내부망) PC에서 동작하고, 휴대폰 앱과는 자료 파일로 주고받습니다.",
 "icons":{"16":"icon-16.png","32":"icon-32.png","48":"icon-48.png","128":"icon-128.png"},
 "action":{"default_title":"주간회의 열기","default_icon":{"16":"icon-16.png","32":"icon-32.png"}},
 "background":{"service_worker":"bg.js"},"permissions":[],"offline_enabled":True}
KEY=os.environ.get("EXT_KEY","").strip()
if KEY:man["key"]=KEY  # 고정 ID(폴더 위치가 바뀌어도 자료 유지)
json.dump(man,open(out+'/manifest.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
z=out.rstrip('/')+'.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as zf:
    for root,_,fs in os.walk(out):
        for f in fs:p=os.path.join(root,f);zf.write(p,os.path.relpath(p,out))
print('built',out,z,n[0],'scripts')
