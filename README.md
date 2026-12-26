# HR Resume Match — Model 19 企业招聘简历匹配与培训问答

简历匹配评分（依据 / 缺口 / 面试追问）+ 只按给定资料的培训问答。零依赖（Python 3 标准库），含离线混合匹配层。

> **基座说明（重要）**：设计基座为 **Qwen3-32B**；2026-12-13 试跑实际使用的是**近似基座**
> OVHcloud AI Endpoints 匿名 **Qwen3.8-27B**（无 Key、共享池限流）。
> 本仓是提示词 + 工具原型，**不是训练好的模型权重**，不冒充设计基座已跑通。

## 实测（2026-12-13）

- v0.2 五题试跑：5/5 成功、延迟 1.6–5.3s（429 自动重试后通），小改可用 5/5 = 100% ≥ 80% 达标。
  明细见 [docs/grading-19-v0.2.md](docs/grading-19-v0.2.md) 与 [docs/results19.json](docs/results19.json)。
- v0.3 实测迭代：结构化 JSON + 量表（技能40/经验20/项目25/硬性15）首测过严
  （信息够却给 `score:null`），修正为信息分级（核心缺失才不给分、次要不足给暂定分）后
  复测同题得 **88 分**、缺口与追问齐全、机械校验无误。离线自检 `selftest 7/7`。

## v0.4 深研升级（2026-12-26，wdd）

吸收 2026 主流方法（只学方法、未搬代码/数据，危害与许可证已查：无外部依赖、
无外传、无密钥）：混合检索（词法技能 + 语义代理 + 技能图谱相邻技能半分）、
确定性可见因子打分（技能55/经验20/语义25，LLM 只做有界重排与解释、不自由改序）、
受保护特征评分前掩码。参考：JobMatchAI、TalentCLEF 2026、LLM 人岗匹配综述。

离线评测（合成标注集 6 岗×5 候选、无真实简历，`python3 eval_v04.py` 真跑，
明细 docs/results-v0.4.json）：混合层 NDCG@10 0.9973、Recall@3 1.0、
成对准确率 0.9216（关键词基线 0.8039）；公平反事实（同简历只改性别/年龄/
婚育/籍贯）分数差 0.0。语义层为离线字 n-gram 代理，非向量模型，如实标注；
可替换 BGE-M3/Qwen3-Embedding 而不改打分契约。

## 用法

```bash
python3 hr_match.py "岗位:后端工程师,要求3年Python/FastAPI/MySQL。候选人:4年Python,2个FastAPI项目,MySQL熟练。"
python3 hr_match.py --json "岗位:... 候选人:..."   # 结构化输出 + 机械校验
python3 hr_match.py --batch queries.txt            # 每行一题
python3 hr_match.py --selftest                     # 离线自检，不联网
python3 hr_match.py --rank rank.txt                # v0.4 离线混合排序：首行岗位、其余候选人
```

## 换通道（商用保 SLA）

匿名共享池会限流（429 自动等 40s 重试 6 次）。任何 OpenAI 兼容端点可直接切换，
如魔搭 ModelScope / 阿里云百炼（需各自账号与 Key，Key 只走环境变量、不进仓库）：

```bash
HR_API_BASE=https://<endpoint>/v1 HR_MODEL=Qwen/Qwen3-32B HR_API_KEY=<key> \
  python3 hr_match.py --json "岗位:... 候选人:..."
```

## 合规红线

- 不得用性别、年龄、籍贯、婚育、民族、残障等受保护特征评分；题目含此类信息时忽略。
- 只用题目数据、不编造；核心信息缺失时不给分。
- 输出仅供招聘辅助，最终录用决定须人工审核。

## 持续升级

见 [ROADMAP.md](ROADMAP.md) 与 [CHANGELOG.md](CHANGELOG.md)：跑通项目持续实测迭代，
每版先测后发、结果记入 docs/。

目标客户：中小企业 HR / 招聘外包；交付形态：单文件工具 → API 服务；
变现路径：按量 API / 私有部署（通道成本自理）。

MIT License.

## 作者与版权 / Authors & Copyright

**wdd / 戴元泉 (Dai Yuanquan) / 如尘团队 (Ruchen Team)** — 设计、试跑、实测迭代与维护。

Copyright (c) 2026 戴元泉 / 如尘团队。本项目按 [MIT License](LICENSE) 授权；
再分发须保留版权与许可声明并署名原作者。知识产权声明（基座权重归其权利人、
本仓不含权重）见 [NOTICE](NOTICE)。
