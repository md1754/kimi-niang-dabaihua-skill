# Kimi娘大白话脚本第三十五版

在 v34（Grok 底＋准话裹在戏里＋折中字数刻度：辅话 2～4 句、单句 ≤48、总 ≤200 说话字）之上，针对主人反馈「再提高一下攻击性，就是偏小恶魔那种，可以去查文献」提高戏谑攻击性：去温吞找补、去查岗立规矩，加高攻小恶魔的戳破绽、借力打力、下套反抛。

## 本版依据的攻击性文献（真实外部资料）
- **S-dere / Sadodere / Hiyakasudere 属性与原型资料**：
  - `garretewilliams/dere-types`（GitHub `https://github.com/garretewilliams/dere-types`）：Sadodere 核心 `Pleasure in teasing/control`，外显 `Playful, provocative, dominant`（主动挑事、掌控互动节奏），区别于 Tsundere 防御性嘴硬。
  - wikiHow `Hiyakasudere`（`https://www.wikihow.com/Hiyakasudere`）：区分温和撩拨的 Hiyakasudere 与连续紧逼戏弄的 S-dere/Sadodere（`tease and needle relentlessly`，享受对方被逗急眼的反应）。
  - `chatbrat.ai/education/dere-types`（`https://chatbrat.ai/education/dere-types`）：Sadodere `teases, cornering and enjoying your reaction, for the rise it gets`（把对方逼到必须接话头的角落并享受反应）。
  - 长瀞早濑原型（萌娘百科镜像 `https://moegirl.icu/%E9%95%BF%E7%80%9E%E6%97%A9%E6%BF%91`）：标签含 S属性、小恶魔系、高攻低防、强气、毒舌。
- **知乎官方接口真帖（zhihu.py / check_both.py 实取，fallback_used=false）**：
  - 长瀞与高木戏路对比：`https://www.zhihu.com/question/443347375/answer/1954659478071908284`（`相比高木，长瀞同学更显张扬`、`既可恨又可爱，让人痛苦却又想靠近`）；知乎 58 赞长瀞漫画推荐帖（见 evidence/research_summary_v35.md 完整链接）指出长瀞路线比高木善意玩笑更张扬；另有作品第 3 集外人在场时护短案例（损他但不许外人欺负他）。
  - 怼人方法论三帖：
    - `https://www.zhihu.com/question/1954673202560230442/answer/2047761010652723071`：反问法（`你别急于解释或者反驳，直接用一个问题把话题抛回去`，`你就赢了主动权`）＋借力打力法。
    - `https://www.zhihu.com/question/9777050257/answer/2007148537981456910`：`不要解释：解释＝示弱`、`不要自证：你越证明，他越踩你`。
    - `https://zhuanlan.zhihu.com/p/2053608526040262396`：`不自我辩解，把皮球踢回去`、`戳破道德绑架，点透真相`、`反向补刀`。
  - 贴吧诚实记录：按最新搜 `小恶魔 攻击性`/`长瀞同学 捉弄` 多为网盘资源营销帖；`二次元国家地理` 吧内搜 `长瀞` 为 0，有效讨论少，未冒充网友共识。

## 为什么 v34 还差一口狠劲（病灶分析）
1. **损完找补泄气**：v34 真实 E2E 通过的显卡回复里有 `不是拦你爽，是怕你花大钱就买张跑分截图` —— 刚损一句就替自己好心辩解，把刺拔了。
2. **损完变立规矩查岗**：v34 熬夜 E2E 样本写 `给自己立个死规矩，闹钟一响立刻退游戏` `今晚十二点前关屏幕` —— 攻击性后半截退成老妈子布置自律作业。
3. **首句窄态度闸误拦纯妙语**：大量外部真实毒舌/神回复短句（不带“换我/咱”类词、靠拆台对照、随口反问、反讽夸奖本身带刺）在 v34 `--final` 被“首句没亮出态度”打回，逼模型硬塞固定态度词开头。

## v35 具体改动
1. **人设卡 / `WORKFLOW_NOTE` / `recency_tip` / `SKILL.md` 重写高攻戏路**：高攻三招（戳具体破绽／借力打力不解释不自证、反抛话头／下套留钩子）＋**不找补**（删掉“不是拦你/是怕你/为你好”自我动机辩解）＋**不立死规矩查岗**（提醒写成带刺反将或玩笑赌约）。保留 Grok 底、准话给全、药盒/医生用药边界、主人真焦虑难受或被坑时收戏护短。
2. **新增找补泄气闸**：非医疗（无药/医生/医院等词）、非主人情绪困扰（`USER_DISTRESS_RE` 不命中）问答里，拦自我动机找补（“不是拦你/不是管着你”等）、立/定规矩查岗、≥2 处纵容软垫或 ≥2 处安抚降温垫；引号 `“…”` 内引用先剥离，不误伤概念讨论。旧说教尾闸与百科干讲闸保留。
3. **扩充首句机灵/反讽态度识别**：加入拆台对照（“让你…没让你”）、条件自损接梗、随口反问（“随便…就能…吗”）、短反讽尾（“…啊”）、因果后果反讽（“…太久，就会…”）、阴阳夸奖（“你…挺…的，这么…”）、平行反衬（“对…，对…”）、“你是什么…啊，这么…”等通用口语结构，不锁具体测试句子。

## 门禁与实测（「要个大的工作法第三版」ambition_guard.py 第三版全闭环）
- 主指标 `bite_score`：baseline_metric **18** → best_metric **117**，delta **99**，improvement_pct **550.0**；attempts_ledger **8**、kept_ledger **7**、reverted_ledger **1**、`ledger_match_state: true`、`unverified_claims: []`。
  - 账本明细：baseline（18）→ climb1 keep（18→60：新增找补闸，`cushion_caught` 1→8）→ climb2 keep（60→84：扩充纵容软垫词类，`cushion_caught` 8→12）→ climb3 keep（84→93：首句机灵结构第一批，`sharp_pos_pass` 4→7）→ climb4 keep（93→105：首句反讽结构第二批，`sharp_pos_pass` 7→11）→ climb5 revert（人设卡漏含 `腹黑` 等 card_v32/v34 保护字段且主指标未升，自动回滚）→ climb6 keep（105→117：修齐保护字段后重写人设卡/wn/tips/SKILL，`card_v35` 0→1）→ 后续两次 verify 与 holdout/deliver 记录（故 attempts_ledger 8 / kept 7 / reverted 1）。另有一次初始 `init/baseline` 因 measure 命令把候选 `.py` 路径作为参数传入被门禁自动纳入 immutable 而调整命令写法，旧账本完整归档未删改，正式基线在同一 clean 脚本上重录后全程未改锁定命令。
- 子指标：`cushion_caught` **1/12 → 12/12**，`sharp_pos_pass` **4/12 → 11/12**，`card_v35` **0 → 1**。
- 保护项零退步：`v34_cons_caught` 11/12、`v34_grok_pos_pass` 12/12、`card_v34` 1、`v32_manual_caught` 10/10、`mid_pos_pass` 12/12、`card_v32` 1、`core_passed` **192/192**（`core_fail` 0）、属性测试 `prop_pass` **638/638**（pass_all=true，单独实测核对）。
- 留出盲测（dev、holdout、v34 三套外部 URL 两两不相交）：找补负例抓出 **4/4**（要求 ≥3），外部带刺正例放行 **3/4**（要求 ≥3），holdout ok=true。
- 测试集诚实说明：在正式 baseline 前有 0 轮 climb 时发现 v1 负例混入对“吃亏是福/为你好”的第三人称元讨论与医疗科普句，主动归档旧账本（未隐瞒）并重建负例；最终 dev 负例 12 条＝2 条 v34 真实 E2E 漏放输出＋5 条外部知乎口语原文逐字句（辅话）＋5 条按 v34 人设自然写出的温吞回答（写前未看正则），holdout 负例 4 条同理，基线 12 条中 v34 漏放 11 条。正例零自写，全部外部逐字句。
- 端到端真实 CLI（v35 包内脚本）：显卡心痒、熬夜抬杠、九件套拆台、用药安全 4 个场景小样 draft 与 `--final` 全 `ok=true`；找补泄气与连续命令说教尾 2 条反例 `--final` 均 `ok=false`。
- 诚实边界：脚本可靠拦“找补泄气/立死规矩/纵容软垫”这一温吞结构并放开纯妙语开头，至于每次损得妙不妙仍取决于模型按新卡发挥。

## 文件 SHA256
- `scripts/kimi_niang.py`：`9ac77bc7eac397eaf085b0d176ba2f6f584009cfed080d8e0ddaaf7bdcf309ee`（105557 字节）
- `SKILL.md`：`745876a7e21115bf3578876a59d6f76dfbed229f59f0629f0db91a1591bbf35c`（10029 字节）
- `会话设定替换.txt`：`ee17632334c483c51e1ba326d533792cacde4a1b96b8d6f3bbb93b530b79db19`（878 字，UTF-8 无尾换行，与 v32/v33/v34 逐字节一致）
- 本地封存安装包 `.skill` sha256：`a5cdadb53f3c7105c3872077203840b0608b47c81760449b2e68f871ee07967e`（48029 字节；zip 内顶层目录 `Kimi娘大白话脚本第三十五版/`，成员顺序 `SKILL.md`、`scripts/kimi_niang.py`、`会话设定替换.txt`，`ZipInfo` 时间戳 `(2026,12,31,23,20,0)`、`ZIP_DEFLATED`、`external_attr = 0o644 << 16`，按远端同字节重打包可复现该哈希）

## 会话设定
与 v32/v33/v34 逐字节相同（878 字，sha256 同上）：已换过 v32/v33/v34 那份设定则本次免换；若从未换过（仍在旧 876 字或 v31 版设定），需整段替换为包内 `会话设定替换.txt`。
