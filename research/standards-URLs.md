# standards-URLs — 官方来源键 → URL 对照（供 Lead 并入 `references/sources.md`）

> 核验日：**2026-12-17**（Asia/Shanghai）。用于 `references/rules/safety-isolation.md`、`research/standards-compliance.md` 的来源键。
> 说明：IEC 页面为官方 Webstore 公开摘要（完整正文需购买/授权）；UL 页面为官方合格评定机构说明（S2，不是标准正文）；IPC/EC/eCFR 为官方页面/法规文本。**本会话未读任何付费标准正文，未提供条款号/表号/限值。**

## 核心键（safety-isolation.md 使用）

| 键 | 来源（官方 URL） | 核验到的要点 |
|---|---|---|
| `IEC60664-1` | https://webstore.iec.ch/en/publication/107319 （CSV）；基础版 https://webstore.iec.ch/en/publication/59671 | IEC 60664-1:2020+AMD1:2025 CSV；2020 Ed.3.0；摘要：≤AC 1000 V/DC 1500 V、≤30 kHz、≤2000 m |
| `IEC60664-3` | https://webstore.iec.ch/en/publication/26148 | IEC 60664-3:2016 Ed.3.0；涂覆/灌封/模塑；Type 1/2；允许按 60664-1 减间距（有要求/试验） |
| `IEC60664-4` | https://webstore.iec.ch/en/publication/2804 | IEC 60664-4:2005 Ed.2.0；>30 kHz–10 MHz 高频电压应力；与 Part 1/Part 5 联合使用 |
| `IEC60664-5` | https://webstore.iec.ch/en/publication/17120 | IEC 60664-5:2007 **已撤回（withdrawal 2014-12-31）**；勿引用 |
| `IEC62368-1` | https://webstore.iec.ch/en/publication/69308 | IEC 62368-1:2023 Ed.4.0；CORRECTED VERSION 2025-08；AV/ICT 安全；能量源分类/safeguards |
| `UL62368-4TH` | https://www.ul.com/insights/preparing-iec-62368-1-4th-edition | UL 说明：第 4 版尚未在所有地区强制；旧 60950/60065 部件不再无条件接受；关键部件应同版认证 |
| `ULCTI` | https://www.ul.com/services/comparative-tracking-index-cti-iec-60112 | CTI 是 IEC 60112 测试方法；页面只给 CTI 区间示例 → 不作材料组判定 |
| `UL94` | https://www.ul.com/services/flammability-testing | 页面列 UL 94 = 塑料材料/部件/设备燃烧测试标准；材料燃烧等级 ≠ 整机防火合规 |
| `UL746` | https://www.ul.com/services/understanding-ul-746-series-standards | UL 746 系列：746A 短期（含阻燃/耐起痕）、746B 长期老化等；材料评价 ≠ 整机安规 |
| `UL796` | https://www.ul.com/resources/assembly-solder-process-revisions-ul-796ul-796f | UL 796/UL 796F：PWB 相关；页面说明 2022-01-01 起标准化组装焊接工艺评估修订 |
| `ULPCB` | https://www.ul.com/services/pcb-safety-compliance-and-reliability-testing-services | UL PCB 安全/可靠性服务说明；PCB 认证语境 |
| `UL60601` | https://www.ul.com/services/iec-60601-testing-and-certification | IEC 60601/80601 系列：基本安全与基本性能；2020-08 AMD2；版次/采用待核验 |
| `UL61010` | https://www.ul.com/services/iec-61010-testing-assessment-and-certification | IEC 61010 系列：实验室/测量/控制；UL 61010-1 与 CSA C22.2 No.61010-1-12 的 national differences |
| `UL60335-1` | https://www.ul.com/services/iec-60335-1-standard-safety-household-and-similar-electrical-appliances | IEC 60335-1 家用及类似电器安全；页面提到第 6 版影响；最新版待核验 |
| `IPC-DESIGN` | https://www.electronics.org/ipc-design-standards | IPC 设计标准页：IPC-2221 Rev C、IPC-2222 Rev B、IPC-2223 Rev E、IPC-2141 Rev A、IPC-2152 Rev 0 等（2026-12-17） |
| `IPC-RECENT` | https://www.electronics.org/recently-released-ipc-standards-and-documents | 2026：IPC-2223F 等；2025：IPC-A-600M、IPC-6011A；2024：IPC-6012F、IPC-A-610J、IPC J-STD-001J；addenda：IPC-6012EM（to E）等 |
| `IPC6012` | https://www.electronics.org/ipc-6012-endorsement-program | IPC-6012 培训主题：Scope/Material/Visual/Dimensional/Structural/…；与 IPC-A-600 并用 |
| `IPCA600` | https://www.electronics.org/ipc-600-acceptability-printed-boards-endorsement-program | IPC-A-600 验收主题；与 IPC-6012 关系；验收 ≠ 安规 |
| `ECLVD` | https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/low-voltage-directive-lvd_en | LVD 2014/35/EU；50–1000 V AC / 75–1500 V DC；OJEU 协调标准才给符合性推定；2016-04-20 适用 |
| `ECLVDLIST` | https://single-market-economy.ec.europa.eu/single-market/goods/european-standards/harmonised-standards/low-voltage-lvd_en | OJEU 协调标准清单及修订（2023/2723 + 2024–2025 修订；页面有 PDF/XLSX 清单） |
| `ECEMC` | https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/electromagnetic-compatibility-emc-directive_en | EMC 指令 2014/30/EU；发射/抗扰；协调标准清单入口 |
| `ECRED` | https://single-market-economy.ec.europa.eu/sectors/electrical-and-electronic-engineering-industries-eei/radio-equipment-directive-red_en | RED 2014/53/EU；安全健康/EMC/频谱等；网络安全委托条例动态 |
| `ECATEX` | https://single-market-economy.ec.europa.eu/sectors/mechanical-engineering/equipment-potentially-explosive-atmospheres-atex_en | ATEX 2014/34/EU；潜在爆炸性环境设备/防护系统 |
| `ECROHS` | https://environment.ec.europa.eu/topics/waste-and-recycling/rohs-directive_en | RoHS 2011/65/EU；当前 10 种受限物质（Pb、Cd、Hg、Cr(VI)、PBB、PBDE、DEHP、BBP、DBP、DIBP） |
| `ECREACH` | https://environment.ec.europa.eu/topics/chemicals/reach-regulation_en | REACH（EC 1907/2006）框架 |
| `ECBATTERIES` | https://environment.ec.europa.eu/topics/waste-and-recycling/batteries_en | 电池法规 (EU) 2023/1542 框架；全生命周期 |
| `FCC15` | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15 | 47 CFR Part 15（eCFR 现行）：Subpart A/C/E 等目录；15.201/15.203/15.212/15.247/15.407 存在 |
| `FCC18` | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-18 | 47 CFR Part 18 ISM 设备；18.101/18.107/18.109… |
| `FCC2J` | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-2/subpart-J | 47 CFR Part 2 Subpart J 设备授权；2.907/2.911/2.1033；2.1091 mobile、2.1093 portable |
| `FCC11310` | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-1/subpart-I | Part 1 Subpart I 页面确认 §1.1310 RF 暴露限值（仅位置，未摘数值） |
| `IATF` | https://www.iatfglobaloversight.org/ | IATF 官网首页（仅入口；16949 正文未读） |
| `BOOK-ADI` | 本地 `research/books/pcb-miji.txt`（《PCB设计秘籍》第 11 章，PDF p.71–73） | S3 工程书：拼接电容降辐射；内部/外部爬电/间隙仍须符合最终应用；非标准/非限值 |

## 未核验 / 受阻（不要写成事实；详见 `research/standards-compliance.md` §11.7）

- 未取得 IEC 官方直接页：`IEC 60601-1`、`IEC 61010-1`、`IEC 60335-1`、`IEC 60112`、`IEC 61558-1`、`IEC 62477-1`、`IEC 60079-0/-11`、`IEC 62133-2`、`IEC 62619`、`IEC 60529`、`IEC 60601-1-2`、CISPR/IEC 61000 系列等——版次/状态**待核验**，只可列候选族。
- 未核验：FDA/MDR、ISO 26262/21434、AEC-Q、UN 38.3（UNECE）、IECEx、DO-160/DO-254、AS9100D、ECSS、NASA、MIL-STD、UKCA/GB/CCC/PSE/KC 等。
- 访问受阻（2026-12-17）：`www.iec.ch`（202 挑战）、`eur-lex.europa.eu`（202）、`www.fcc.gov`（403，改用 eCFR）、`echa.europa.eu`（403）、`www.iso.org`（403）、`aecouncil.com`（TLS 失败）；`shop.ipc.org`/`shop.electronics.org`（202，改用 IPC 官网）。
- 工具：`web_search` 本次返回 HTTP 401（DeepSeek API 认证失败）；核验用直接访问官方页 + 官方 Webstore 摘要；Brave/Bing 仅用于定位 IEC 出版物 ID，**未把搜索摘要当证据**。
- 本会话未购买/未读任何标准全文；**无条款级、表级、限值级引用**。`research/standards-compliance.md` 为完整研究底稿（含来源分级、引用纪律、preflight、筛选树、风险矩阵、核验日志）。
