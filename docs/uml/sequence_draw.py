import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(fp); plt.rcParams["font.family"]=fm.FontProperties(fname=fp).get_name()
P=["관람객","화면\n(React 페이지)","ApiClient\n(api.ts)","MainApp\n(FastAPI)","Recognizer\n(recognize.py)","FAISS 인덱스\n+ 임계값 T·M","RagAnswerer\n(rag.py)","LLM 서비스"]
x={i:i*2.2 for i in range(len(P))}
msgs=[ # (from,to,text,kind) kind: c=call r=return s=self g=group label
("g","인식",None),
(0,1,"유물을 비춤 / 화면 탭","c"),
(1,2,"recognize(768px JPEG)","c"),
(2,3,"POST /recognize","c"),
(3,4,"recognize(image_bytes)","c"),
(4,4,"quality_issue(): 밝기·선명도 검사 → 불량이면 reject","s"),
(4,4,"embed(): 원본 + 중앙 60%·40% 크롭 (CLIP ViT-B/16)","s"),
(4,5,"search(): 유물별 최고 유사도","c"),
(5,4,"순위 목록","r"),
(4,4,"judge(T, M) → ok / uncertain / reject","s"),
(4,3,"status, artifact_id, score, message","r"),
(3,1,"RecognizeResult","r"),
(1,0,"uncertain·reject: 진동 + 재촬영 안내 음성","r"),
("g","해설 (ok일 때)",None),
(1,3,"GET /narration(id, profile, length)","c"),
(3,3,"narrations.json에서 reviewed=true만 선택","s"),
(3,1,"검수된 해설 텍스트","r"),
(1,0,"TTS 재생 (speechSynthesis)","r"),
("g","추가 질문 (선택)",None),
(0,1,"음성 질문 (STT) 또는 입력","c"),
(1,3,"POST /ask(id, profile, question)","c"),
(3,6,"answer()","c"),
(6,6,"설명 문단 번호와 함께 프롬프트 구성","s"),
(6,7,"call_llm()","c"),
(7,6,"답변 + 근거 문단 번호","r"),
(6,6,"parse_reply(): 근거 없으면 \"자료에 없는 내용이에요\"","s"),
(6,1,"answer, sources","r"),
(1,0,"답변 음성 재생","r"),
]
dy=0.62; H=len(msgs)*dy+3.2
fig,ax=plt.subplots(figsize=(17.5,H*0.62)); ax.set_xlim(-1.2,x[7]+1.4); ax.set_ylim(-H,1.2); ax.axis("off")
for i,p in enumerate(P):
    ax.add_patch(plt.Rectangle((x[i]-1.0,0.15),2.0,0.95,fc="#FFF8E6",ec="#333",lw=1.2))
    ax.text(x[i],0.62,p,ha="center",va="center",fontsize=11.5)
    ax.plot([x[i],x[i]],[0.15,-H+0.4],color="#999",lw=1,ls=(0,(4,3)))
y=-0.5; n=0
for m in msgs:
    if m[0]=="g":
        y-=0.25; ax.add_patch(plt.Rectangle((-1.15,y-0.05),x[7]+2.45,0.36,fc="#E8F1F0",ec="none"))
        ax.text(-1.05,y+0.13,m[1],fontsize=11.5,fontweight="bold",color="#0f5c5c",va="center"); y-=0.45; continue
    a,b,t,k=m; n+=1
    if k=="s":
        ax.annotate("",xy=(x[a]+0.05,y-0.22),xytext=(x[a]+0.05,y+0.05),arrowprops=dict(arrowstyle="-|>",connectionstyle="bar,fraction=-0.9",color="#333",lw=1))
        ax.text(x[a]+0.45,y-0.08,f"{n}. {t}",fontsize=10.5,va="center"); y-=dy*0.45
    else:
        ax.annotate("",xy=(x[b],y),xytext=(x[a],y),arrowprops=dict(arrowstyle="-|>",color="#333",lw=1.1,ls="--" if k=="r" else "-"))
        ax.text((x[a]+x[b])/2,y+0.12,f"{n}. {t}",ha="center",fontsize=10.5)
    y-=dy
plt.savefig("sequence.png",dpi=170,bbox_inches="tight",facecolor="white")
