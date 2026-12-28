#!/usr/bin/env python3
"""Hybrid deterministic matching layer (v0.4) by wdd / 戴元泉 / 如尘团队. MIT.
2026 design absorbed (method only, no external code/data):
- JobMatchAI / TalentCLEF 2026: lexical + semantic + skill-graph hybrid retrieval,
  deterministic visible-factor scoring, LLM only bounded rerank/explain.
- Demographic cues masked BEFORE scoring (counterfactual fairness testable).
Zero dependencies. Semantic proxy = char-ngram TF-IDF cosine (offline);
swap in BGE-M3/Qwen3-Embedding via HR_EMBED_* later without changing score contract.
"""
import math, re
from collections import Counter

# Skill taxonomy: canonical -> synonyms (ESCO-style normalisation, hand-curated small set)
SKILLS={
 "python":["python","py"],"fastapi":["fastapi"],"django":["django"],"flask":["flask"],
 "mysql":["mysql"],"postgresql":["postgresql","postgres","pgsql"],"redis":["redis"],
 "docker":["docker","容器"],"kubernetes":["kubernetes","k8s"],"linux":["linux"],
 "java":["java"],"spring":["spring","springboot"],"go":["golang","go语言"],
 "javascript":["javascript","js"],"typescript":["typescript","ts"],"react":["react"],
 "vue":["vue","vuejs"],"sql":["sql"],"数据分析":["数据分析","data analysis"],
 "机器学习":["机器学习","machine learning","ml"],"深度学习":["深度学习","deep learning"],
 "nlp":["nlp","自然语言处理"],"llm":["llm","大模型","大语言模型"],
 "客服":["客服","客户服务","customer service"],"销售":["销售","sales"],
 "运营":["运营","operations"],"excel":["excel"],"沟通":["沟通","communication"],
 "项目管理":["项目管理","project management"],"测试":["测试","testing","qa"],
 "kafka":["kafka","消息队列"],"微服务":["微服务","microservice"],
}
# Skill graph RELATED_TO edges (adjacent skill gives partial credit, capped)
RELATED={"fastapi":["python","django","flask"],"django":["python","fastapi"],"flask":["python"],
 "mysql":["sql","postgresql"],"postgresql":["sql","mysql"],"sql":["mysql","postgresql"],
 "kubernetes":["docker","linux"],"docker":["linux","kubernetes"],"react":["javascript","typescript"],
 "vue":["javascript","typescript"],"typescript":["javascript"],"机器学习":["python","数据分析","深度学习"],
 "深度学习":["机器学习","nlp"],"nlp":["机器学习","llm"],"llm":["nlp","python"],
 "kafka":["微服务"],"微服务":["docker","kafka"],"数据分析":["sql","excel","python"]}
PROTECTED_PATTERNS=[r"性别[:：]?\s*\S+",r"\d+\s*岁",r"年龄[:：]?\s*\d+",r"籍贯[:：]?\s*\S+",
 r"已婚|未婚|婚育[:：]?\s*\S+",r"民族[:：]?\s*\S+",r"怀孕|残障|男士|女士|先生|小姐"]
def mask_protected(text):
    masked=text; hits=[]
    for p in PROTECTED_PATTERNS:
        masked,n=re.subn(p,"",masked)
        if n: hits.append(p)
    return masked,hits
def extract_skills(text):
    t=text.lower().replace("mysql"," mydb "); found=set()
    if "mydb" in t: found.add("mysql")
    for canon,syns in SKILLS.items():
        if any(s in t for s in syns): found.add(canon)
    return found
def _ngrams(text):
    t=re.sub(r"[\s，。；：、,.!?！？;:]","",text.lower()); return Counter(t[i:i+2] for i in range(len(t)-1))
def cosine(a,b):
    va,vb=_ngrams(a),_ngrams(b)
    if not va or not vb: return 0.0
    dot=sum(va[k]*vb.get(k,0) for k in va)
    return dot/(math.sqrt(sum(v*v for v in va.values()))*math.sqrt(sum(v*v for v in vb.values()))+1e-9)
def years(text):
    m=re.findall(r"(\d+(?:\.\d+)?)\s*(?:年|years?|yrs?)",text.lower()); return max((float(x) for x in m),default=None)
def score_pair(job,candidate):
    """Deterministic visible-factor score 0-100. LLM must not override order freely."""
    job_m,jh=mask_protected(job); cand_m,ch=mask_protected(candidate)
    req,have=extract_skills(job_m),extract_skills(cand_m)
    direct=req&have; adjacent=set()
    for s in req-direct:
        if any(r in have for r in RELATED.get(s,[])): adjacent.add(s)
    skill=(len(direct)+0.5*len(adjacent))/len(req) if req else 0.0
    jy,cy=years(job_m),years(cand_m)
    exp=1.0 if (jy is None or cy is None) else min(cy/jy,1.0) if jy else 1.0
    sem=cosine(job_m,cand_m)
    total=round(55*skill+20*exp+25*sem,2)
    return {"score":total,"factors":{"skill":round(skill,3),"experience":round(exp,3),
      "semantic":round(sem,3)},"required":sorted(req),"matched":sorted(direct),
      "adjacent":sorted(adjacent),"missing":sorted(req-direct-adjacent),
      "protected_masked":bool(jh or ch)}
def rank(job,candidates):
    scored=[(i,score_pair(job,c)) for i,c in enumerate(candidates)]
    return sorted(scored,key=lambda x:-x[1]["score"])
