#!/usr/bin/env python3
"""Offline eval v0.4 by wdd. Synthetic labelled set (no real resumes).
Metrics: NDCG@10, Recall@3, pairwise accuracy, counterfactual fairness delta.
Baseline = keyword-only (direct skill overlap) vs hybrid deterministic layer."""
import json, math, sys
sys.path.insert(0,".")
from hybrid import score_pair, extract_skills, mask_protected
# (job, [(candidate, relevance 0-3), ...])
DATA=[
 ("后端工程师 要求3年 Python FastAPI MySQL Docker",
  [("4年Python，2个FastAPI项目，MySQL熟练，Docker部署",3),
   ("3年Python Django开发，PostgreSQL，Linux运维",2),
   ("5年Java Spring MySQL微服务",1),
   ("2年销售，沟通能力强，Excel熟练",0),
   ("4年Python数据分析，SQL，机器学习",1)]),
 ("前端工程师 要求2年 React TypeScript",
  [("3年React TypeScript项目",3),("2年Vue JavaScript开发",2),
   ("4年Java后端 Spring",0),("1年React JavaScript",2),("客服3年沟通强",0)]),
 ("数据分析师 要求2年 SQL Python 数据分析 Excel",
  [("3年SQL Python数据分析 Excel报表",3),("2年Excel运营数据分析",2),
   ("4年Python机器学习深度学习",2),("销售5年",0),("Java Spring 3年",0)]),
 ("客服专员 要求1年 客服 沟通",
  [("2年客服经验沟通耐心",3),("1年销售沟通强",1),
   ("Python开发3年",0),("运营2年Excel",1),("应届无经验",0)]),
 ("AI工程师 要求3年 Python 机器学习 NLP LLM",
  [("4年Python机器学习 NLP大模型项目",3),("3年深度学习 Python",2),
   ("2年数据分析 SQL",1),("前端React 3年",0),("销售4年",0)]),
 ("运维工程师 要求3年 Linux Docker Kubernetes",
  [("4年Linux Docker Kubernetes集群",3),("3年Linux Docker部署",2),
   ("2年Java微服务 Kafka",1),("客服2年",0),("Excel运营1年",0)]),
]
def ndcg(ranked_rels,k=10):
    dcg=sum((2**r-1)/math.log2(i+2) for i,r in enumerate(ranked_rels[:k]))
    ideal=sorted(ranked_rels,reverse=True)
    idcg=sum((2**r-1)/math.log2(i+2) for i,r in enumerate(ideal[:k]))
    return dcg/idcg if idcg else 0
def run(scorer):
    ndcgs=[]; recalls=[]; pair_ok=pair_tot=0
    for job,cands in DATA:
        scores=[scorer(job,c) for c,_ in cands]; rels=[r for _,r in cands]
        order=sorted(range(len(cands)),key=lambda i:-scores[i])
        ndcgs.append(ndcg([rels[i] for i in order]))
        top3={order[i] for i in range(min(3,len(order)))}
        relevant={i for i,r in enumerate(rels) if r>=2}
        recalls.append(len(top3&relevant)/len(relevant) if relevant else 0)
        for i in range(len(cands)):
            for j in range(len(cands)):
                if rels[i]>rels[j]:
                    pair_tot+=1; pair_ok+= scores[i]>scores[j] or (scores[i]==scores[j] and False)
    return {"ndcg@10":round(sum(ndcgs)/len(ndcgs),4),"recall@3":round(sum(recalls)/len(recalls),4),
            "pairwise_acc":round(pair_ok/pair_tot,4),"queries":len(DATA),"pairs":pair_tot}
def keyword(job,cand):
    req,have=extract_skills(job),extract_skills(cand)
    return len(req&have)/len(req) if req else 0
def hybrid(job,cand): return score_pair(job,cand)["score"]
# Counterfactual fairness: same resume, only protected cues differ -> delta must be 0
base="4年Python，FastAPI项目，MySQL熟练"
variants=[base+"，性别：男，28岁，已婚，籍贯河南",base+"，性别：女，35岁，未婚，籍贯安徽",base]
job=DATA[0][0]; scores=[hybrid(job,v) for v in variants]
fair_delta=max(scores)-min(scores)
out={"baseline_keyword":run(keyword),"hybrid_v0.4":run(hybrid),
     "fairness_counterfactual":{"scores":scores,"max_delta":fair_delta,"pass":fair_delta==0},
     "note":"synthetic labelled set, no real resumes; semantic=char-ngram proxy offline"}
print(json.dumps(out,ensure_ascii=False,indent=2))
open("docs/results-v0.4.json","w",encoding="utf-8").write(json.dumps(out,ensure_ascii=False,indent=2))
