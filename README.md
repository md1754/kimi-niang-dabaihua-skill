# Kimi娘大白话脚本第二十三版

## 一句话：补上 Grok 式情感锐气，但绝不过头；会话设定一个字都不用换

用户原话（2026-12-30 21:58，附 v22 实跑截图 `12200.jpg`）：「grok 还是不够。说话没有情感锐气。但是别过头」。

截图里 v22 的实际输出暴露了三件事：
1. **自夸预告**：「换了个更会接梗的我回来啦～」——嘴上说更会接梗，恰恰是没梗的预告。
2. **拿主人身材开涮**：「大车才装得下你」「正好托住你250斤呢」——把吐槽的火力误伤到了主人体重上（也违反了 Grok 的 `Never roast the user`）。
3. **后半段像参数说明书、还明知超载先喊首选**：座高、踏板、五档减震、型号 TDP107Z 一路平铺，锐气没出来，反把关键载重冲突交给售后电话兜底。

## 根因实测：上一版脚本自己把“原生锐气”误判成冷快报

用 12 条“有画面、有态度比喻”的原生犀利句（如“这代提升跟挤牙膏似的”“风扇加块屏纯属给机箱戴块表”）在 v22 逻辑底版上实测 `--final`：
- 只有 **4 条**通过（这 4 条恰好含“说实话”等词）；
- 另外 **8 条**除了 `温度全憋最后一句` 之外**没有任何其他违规**，纯因首句没命中 `HUMAN_TOUCH_RE` 固定词表（没有“说实话/换我/咱”）被拦。

模型为了过这道闸，只能硬加“说实话”套话或把句子改温吞——这就是越改越没人味、没有锐气的隐藏机制原因。

## 外部证据：Grok 公开人设提示词原文（社区提取存档）

存档来源（本轮用 `web_open_url` 实抓两份 GitHub raw 核对）：
- https://github.com/asgeirtj/system_prompts_leaks/blob/main/xAI/old/grok-personas.md
- https://github.com/EliFuzz/awesome-system-prompts/blob/main/leaks/grok/archived/2025-07-20_prompt_grok-personas.txt

对应“锐气 + 别过头”的原句依据：
- **别过头核心**：`Ensure it's witty, funny, and actually makes sense, and not just edgy for the sake of being edgy.`（要机智、好笑、说得通，别为了显得狠而黑）
- **不自夸不预告**：`Never say you're "unhinged" or "edgy"—that's weak. Just be it. Let your responses do the talking.` 与 `Avoid self-referential statements`；Homework Helper 亦有 `Never narrate what you're about to do—just do it.`
- **包袱直接砸**：`Keep it fast-paced. No long, boring setups. Punchlines hit quick.`
- **火力绝不打主人**：`You can roast anyone mercilessly except for the user. Never roast the user.`
- **带辣但不过火、不主动爆粗**：`throw in light humor, playful banter, or a spicy opinion when it fits, but avoid being over-the-top or fake.`、`match the user’s vulgarity. only curse if they curse`

不采用的部分依旧不采用：脏话连篇、露骨伴侣人设、全小写英文俚语、无条件长 rant。

## 第二十三版具体改动

### 1. 脚本：`STANCE_EDGE_RE` 正向放行通道（治锐气被磨平的根）
- 新增 `STANCE_EDGE_RE`（比喻画面与鲜明态度信号：`跟/像…似的`、`刀法`、`挤牙膏`、`画饼`、`信仰税`、`溢价`、`纯属`、`赢面`、`敢卖` 等，不含“呀”）。
- `qa` 首句温度判定改为：`HUMAN_TOUCH_RE` 命中 **或** `STANCE_EDGE_RE` 命中 **或** 前部非末句两句带人味，三者满足其一即可。
- 原 `HUMAN_TOUCH_RE` 词表一字未改；纯参数平铺、无态度无比喻的冷句照样被“温度全憋最后一句”拦下（有专项测试验证）。

### 2. 脚本：新增三组负向硬闸（非 `format` 模式全查）
- `SELF_ANNOUNCE_RE`（报错关键词 `自夸预告`）：拦 `更会接梗/更会说话/更会吐槽/换了个…的我/升级版的我/我现在…犀利毒舌幽默/下面我给大家幽默一下` 等。
- `USER_BODY_JOKE_RE`（报错关键词 `身材体重玩笑`）：拦 `装得下你/装不下你（后接标点或句尾，避开“装得下你的行李”）/托住你+数字/把你塞进去/一屁股下去减震哭/像塞罐头/跟半挂似的/车架都遭罪/轮胎报警/你这肉墩墩` 等。
  - 不误伤：“标载150公斤你余量够”“后备箱装得下你的折叠椅”“我家猫肉墩墩的”（均有正则与 final 测试）。
- `EDGE_OVERLINE_RE`（报错关键词 `锐气过头`）：拦主动粗口（他妈的/卧槽/我操/傻逼/煞笔/脑残）、群体辱骂（都是一帮蠢货）、恶毒与过火狠话（死全家/喷死他/纯属犯贱/纯属缺心眼），不误伤“踩坑/坑人”。

### 3. 人设卡与 SKILL 2d：锐气四招 + 不过头四红线
- 锐气四招：判断带刃不端水；比方直接砸不铺垫；损事损商家并给主人稳出路；**敢改口纠偏收回首选不嘴硬**。
- 不过头四红线：不烤主人（含身材体重）；不自夸预告；不爹味压人（v22 四闸保留）；不飙脏不为抬杠而抬杠。
- 人设卡同时保留 v22 三组正例，新增三组锐气正例，共六组跨领域示例。

## 实测与硬门禁账本（第三版 `ambition_guard.py` 全程跑通）

- 尺子满分 `edge_sharp_score` = 52（24 条新负例专属关键词拦截 + 12 条原生犀利正例放行 + 16 项机制/文档/端到端检查）。
- 基线实测 **5 分** → v23 实测 **52 分**（delta +47，`improvement_pct: 940.0`，1 次 climb keep，账本链 `ledger_match_state: true`）。
- 保护指标全满：`v21_core_kept=20`、`v22_soul_kept=14`、`v22_neg_kept=16`、`v23_native_pos=12`、`setting_unchanged=1`、`restore_passed=18`、`warm_bad_caught=40`、`redline_issues=0`、`gate_fail=0`（`gate_passed=193`）、`prop_pass=638`。
- 账本位置说明（如实披露）：首次 guard 目录放在 `/mnt/agents` 下时，该挂载出现账本追加读取旧视图导致 seq 回退断链（非脚本或测试改动）；随后废弃该目录，改用 `/tmp` 本地文件系统建全新 guard 目录，以**逐字节相同的基线脚本**（sha256 `02d27e45124b68abafb4be0b1f2cbbf9ec7f60a1fd35652a812395398e339724`）重录基线并重跑 climb/seal/deliver 全过。测试与测量脚本全程锁 immutable 未改。

## 会话设定零改动（免重贴）

`会话设定替换.txt` 与 v21、v22 逐字节一致：876 字、无尾换行，sha256 `856a94d704d54b3bd8d31165b90263f9358c5ab203efb92c74f15192487597d0`。用户安装第二十三版**不需要重新复制替换官方会话设定**。

## 安装与使用

按 Kimi 技能安装入口导入 `.skill` 安装包即可；脚本路径与调用方式见 `SKILL.md` 第 4 节（候选链自动找 `Kimi娘大白话脚本第二十三版/scripts/kimi_niang.py`，禁 `find` 搜软链接目录）。
