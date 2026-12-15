# Changelog

## v0.3.0 — 2026-12-13
- 结构化 JSON 输出（--json）+ 机械校验（分数范围/必填/信息不足一致性）。
- 量表评分：技能40/经验20/项目25/硬性15；信息分级：核心缺失才不给分，
  次要不足给暂定分（实测修正：首测过严给 null，复测 88 分）。
- --batch 批量、--selftest 离线自检 7/7、通道经 HR_API_BASE/HR_MODEL/HR_API_KEY 切换。
- 发表 GitHub 公开仓，署名wdd，MIT + NOTICE 知识产权声明。

## v0.2 — 2026-12-13
- 近似基座 OVHcloud 匿名 Qwen3.8-27B 五题试跑 5/5 达标（设计基座 Qwen3-32B）。
- 防歧视、信息不足不编分、max_tokens 3000、429 等40s重试6次。

作者：wdd。
