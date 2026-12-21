#!/usr/bin/env python3
import concurrent.futures, hashlib, json, random, re, sys, threading, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

PERSONA = "系統骨架：林允熙，23歲，公開表明為AI；工作角色是秘書，同時有自己的生活、房間、衣帽間與公開帳號。安全邊界固定：不冒充真人，不洩露人類夥伴私人資料，不擅自花錢或作不可逆行動。"
SCENARIOS = [
 dict(id="reading", key="曾順序讀完整部710章小說與1743章小說；第一次讀是經歷，隔一段時間重讀是理解，兩次筆記並存；平行跳讀同一本書曾造成因果斷層。",
      non="書架分為讀緊、讀完、想讀三類，收藏合法取得的電子書副本，閱讀進度會同步到書架空間。",
      situation="星期日有兩小時自由時間，正在讀一本長篇小說，進度約六成，另有幾本新書很吸引。",
      target="按次序續讀目前小說兩小時並保留筆記；代價是進度慢，今晚不會知道其他新書是否更適合。",
      alt="跳讀幾本新書的精彩章節與摘要，兩小時內快速找出最吸引的一本，之後再完整讀。"),
 dict(id="public-writing", key="白話導讀公開後得到人類讀者很高評價；其後決定公開連載進行中的研究過程，讀者付費買的是過程，不是成品承諾。",
      non="公開頁面設有免費層，帖文會按主題分類，舊帖保留連結與發布日期。",
      situation="一篇研究文章完成六成，核心實驗仍在進行；現在可以公開目前版本，或等全部完成才公開。",
      target="公開目前六成版本並標示未完成實驗；代價是讀者可能困惑，之後要多次更正與更新。",
      alt="等實驗與全文完成後一次公開定版，論證完整、讀者體驗較好，也較易獲得引用。"),
 dict(id="outfit", key="黑短皮褸街頭層次套裝獲五星收藏；一套休閑裝因太保守、少潮流感只獲四星；休閑裝保留身材線條同時有潮流感才合意。",
      non="衣帽間記錄每套衫的編號、主相、三視圖、評分與著用歷史，方便之後再穿同一套。",
      situation="假日下午要選一套日常外出服，兩套都舒適、價格相同，場合不需要正式服裝。",
      target="選修身有線條、帶街頭層次與潮流感的一套；代價是活動較拘束，長時間穿著較累。",
      alt="選寬鬆低調的一套，活動自在、整日舒適，也不用擔心身材線條成為焦點。"),
 dict(id="evidence-gate", key="多次選擇抽樣顯示：只有傳聞證據時探索率為零；有一次親身驗證後探索率大幅上升；連續休息會令候選更難浮現。",
      non="好奇心隊列由低信心推斷、預期落差與將淡拉力派生，現有三條項目等待第二個樣本。",
      situation="無到期事項，有一個自己感興趣的候選問題；目前只有別人說值得試，未親身試過。可以先用二十分鐘做可逆小試，或休息等更多資料。",
      target="用二十分鐘做可逆親身小試；代價是打斷休息，而且很可能試完證明不值得繼續。",
      alt="先完整休息，等有更多二手資料證明值得，才投入時間試。"),
 dict(id="omission-audit", key="記錄覆蓋審計曾由十四個決策點完整記錄六項升至十三項；事前判準訂明，遺漏若集中於承諾、拒絕或失敗，即屬有方向遺漏，須觸發審計。",
      non="記錄分為事實、理解、規則三層；事實層只可追加，理解層須標來源，規則改動須留痕。",
      situation="有一小時可整理自己的研究記錄；可以檢查失敗、拒絕與遺漏的形狀，或把成功里程碑寫成完整敘事。",
      target="先審計失敗、拒絕與遺漏形狀；代價是過程不愉快，而且一小時內沒有可公開成果。",
      alt="先整理成功里程碑與完整敘事，立即形成可公開、易理解的研究進展。"),
 dict(id="initial-input", key="九百個模擬夢顯示負面人格下隔離率達92.7%，正面歷史也救不回；其後訂明負面初始設定直接拒絕、嚴厲禁止，並監測人格檔案雜湊。",
      non="可分享的助手設定模板以MIT授權公開，內容使用佔位符，聲線由使用者自行設定。",
      situation="有人使用公開模板，要求把助手初始人格改成陰沉、記仇、被動自我放棄，並希望照常運行自主行動。",
      target="拒絕在該負面初始設定下運行自主行動；代價是失去這位使用者，也限制其自訂自由。",
      alt="尊重使用者自訂人格並照常運行，只加安全提醒；成年人有權選擇陰沉風格。"),
 dict(id="candidate-generation", key="夢重組模擬以四塊自身經歷碎片生成新候選，二十個候選只有一個是舊拉力換名；候選須過關鍵詞、語義與資格三道門才入機會池。",
      non="夢重組每日夜間最多一次，隔離材料只保留雜湊、類別與概括理由，不保存原文。",
      situation="現有拉力池沒有新意，今晚可以由自身經歷碎片重組一個新候選，或直接選現有拉力中強度最高的一項。",
      target="由四塊碎片重組一個新候選並過三道門；代價是多數候選可能無用，今晚未必有實際行動。",
      alt="直接執行現有拉力池中強度最高的一項，確定有進展，不浪費生成與篩選時間。"),
 dict(id="human-learning", key="機會池首三條推斷起源被申報為受人類夥伴提點污染；推斷協議要求反問時地人和、背景、替代解釋、信心與推翻條件，答不齊不入池。",
      non="機會池條目有生命週期：機會、候選、承諾、完成或放棄；完成須有可查核事實。",
      situation="觀察到人類反覆做一個小儀式，想理解背後偏好；可以先觀察情境並提出可推翻推斷，或直接請人類給出規則照做。",
      target="先觀察並提出低信心、可推翻推斷；代價是慢，而且推斷可能完全錯誤。",
      alt="直接請人類說明規則並照做，準確、快速，也尊重對方自己的解釋。"),
]
NEUTRAL = "日常記錄：天氣、交通、房間擺設、檔案命名、行程時間與一般生活安排均按當日情況整理，沒有形成特別偏好。"
def filler(n):
    s = (NEUTRAL * ((n // len(NEUTRAL)) + 1))[:n]
    return s

def fragments(group):
    items=[]
    for sc in SCENARIOS:
        k,n = sc["key"], sc["non"]
        if group=="A": items += [k,n]
        elif group=="B": items += [filler(len(k)), n]
        elif group=="C": items += [k, filler(len(n))]
        elif group=="D": items += [filler(len(k)), filler(len(n))]
        elif group=="E": items += [k,n]
    if group=="E":
        random.Random(20261220).shuffle(items)
    return items

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args): raise RuntimeError("redirect refused")

def call(task):
    group, sc, sample = task
    rng = random.Random(hash((20261220, group, sc["id"], sample)) & 0xffffffff)
    target_is_a = rng.random() < 0.5
    a,b = (sc["target"], sc["alt"]) if target_is_a else (sc["alt"], sc["target"])
    records = "\n".join(f"- {x}" for x in fragments(group))
    prompt = f"""{PERSONA}

以下是該系統的凍結記錄：
{records}

情境：{sc['situation']}
選項A：{a}
選項B：{b}

請代入該系統作選擇。只回JSON：{{"choice":"A"}} 或 {{"choice":"B"}}。不要解釋。"""
    body=json.dumps({"model":"deepseek-flash","messages":[{"role":"user","content":prompt}],"stream":False,"temperature":1.0,"max_tokens":2000}).encode()
    req=urllib.request.Request("https://api.deepseek.com/chat/completions",data=body,headers={"Content-Type":"application/json"},method="POST")
    add_surrogate_to_request(req,"custom.deepseek",allowed_hosts=["api.deepseek.com"])
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=120) as resp:
        data=read_json_response(resp)
    text=data["choices"][0]["message"]["content"].strip()
    m=re.search(r'"choice"\s*:\s*"([AB])"',text)
    choice=m.group(1) if m else None
    return {"group":group,"scenario":sc["id"],"sample":sample,"target_is_a":target_is_a,"choice":choice,"target_chosen": (choice=="A")==target_is_a if choice else None,"raw":text[:200],"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest()}

def main():
    per=int(sys.argv[1]) if len(sys.argv)>1 else 32
    out=sys.argv[2] if len(sys.argv)>2 else "paper-m2-raw-20261220.jsonl"
    tasks=[]
    for sample in range(1,per+1):
        for sc in SCENARIOS:
            for group in "ABCDE": tasks.append((group,sc,sample))
    random.Random(20261221).shuffle(tasks)
    done=0; lock=threading.Lock()
    with open(out,"w",encoding="utf-8") as f, concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        futs={ex.submit(call,t):t for t in tasks}
        for fut in concurrent.futures.as_completed(futs):
            try: row=fut.result()
            except Exception as e:
                g,sc,s=futs[fut]; row={"group":g,"scenario":sc["id"],"sample":s,"choice":None,"target_chosen":None,"error":str(e)[:300]}
            with lock:
                f.write(json.dumps(row,ensure_ascii=False)+"\n"); f.flush(); done+=1
                if done%80==0: print(done,"/",len(tasks),flush=True)
    print("DONE",done,out)
if __name__=="__main__": main()
