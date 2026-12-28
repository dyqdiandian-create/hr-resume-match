# Changelog

## v0.4.0 — 2026-12-26 (wdd)
- 新增 hybrid.py 确定性混合匹配层：技能标准化/同义词、技能图谱相邻半分、
  字 n-gram 语义代理、经验因子、受保护特征评分前掩码；--rank 离线排序。
- 新增 eval_v04.py 合成标注评测：NDCG@10 0.9973、Recall@3 1.0、
  成对准确率 0.9216（基线0.8039）、公平反事实差0.0；docs/results-v0.4.json。
- 方法来源 JobMatchAI/TalentCLEF 2026/LLM人岗匹配综述，只学方法未搬代码数据。

## v0.3.0 — 2026-12-13
- 结构化 JSON 输出（--json）+ 机械校验（分数范围/必填/信息不足一致性）。
- 量表评分：技能40/经验20/项目25/硬性15；信息分级：核心缺失才不给分，
  次要不足给暂定分（实测修正：首测过严给 null，复测 88 分）。
- --batch 批量、--selftest 离线自检 7/7、通道经 HR_API_BASE/HR_MODEL/HR_API_KEY 切换。
- 发表 GitHub 公开仓，署名戴元泉 / 如尘团队，MIT + NOTICE 知识产权声明。

## v0.2 — 2026-12-13
- 近似基座 OVHcloud 匿名 Qwen3.8-27B 五题试跑 5/5 达标（设计基座 Qwen3-32B）。
- 防歧视、信息不足不编分、max_tokens 3000、429 等40s重试6次。

作者：戴元泉 / 如尘团队。

## v0.4.1 — 2026-12-28 (wdd)
- English README with 30-second quick start, worked example output, metrics
  table and feedback issue template; examples/rank.txt one-command demo.
- hybrid.py: experience parser now accepts English "years/yrs" as well as 年.
