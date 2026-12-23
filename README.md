# 365togp · 电吉他六线谱转 Guitar Pro

**[第9周最终版 · 含指法](examples/week09/week_09%20final.gp)**　[两页打印谱](examples/week09/week09_practice.pdf)　[无指法版](examples/week09/week09_astra.gp)　[逐音核对表](examples/week09/printed_tab.csv)　[复核报告](docs/astra-retry-report.md)

第 9 周练习拨片跨弦。打开 `week_09 final.gp` 即可编辑、变速和分段练习。全谱共 7 条乐句，每条 4 小节，使用标准调弦。每日必弹的速度为每分钟 120 拍，周一到周六为 100 拍。周日是技巧说明。

| 练习 | 全谱小节 | 核对重点 |
| --- | --- | --- |
| 每日必弹 | 1–4 | 低音固定在⑥弦，高音在⑤、④、③弦之间切换 |
| 周一、周二 | 5–12 | 依次跨越②弦和③弦，留意换把位置 |
| 周三 | 13–16 | 滑弦和勾弦，最后一个音持续八分音符的时值 |
| 周四 | 17–20 | 第 2、4 小节换弦，每小节末尾都有附点 |
| 周五 | 21–24 | 第 22、24 小节末尾各有一个八分休止符 |
| 周六 | 25–28 | 每个九和弦占两小节，第 26、28 小节末音都是附点八分音符 |

Guitar Pro 8 采用 **A4 纵向两页**，第一页从每日必弹到周三，第二页从周四到周六。每条乐句单独占一行。[周五和周六的实机截图](docs/images/week09-gp8.png)中，两行的左右边缘对齐，周五的两个休止符在五线谱和六线谱上都能看到。

**看谱时请留意附点的位置。** Guitar Pro 8 把六线谱附点放在符杠旁。打印谱按原书习惯把附点放在品位数字右侧，下方另列左手指法。两种排版的时值相同。

## 从旧版到新版

周五第 3 小节的第 1、5、8 个音都在第 4 品，旧版误读成了第 14 品。周六第 3 小节的后五个音也曾被识别成休止符。下图左列是原书局部，中列是旧版，右列是本次转谱。点击可放大。

[![原书截图、旧版转谱和 Astra 新版的四处局部对照](docs/images/week09-comparison.png)](docs/images/week09-comparison.png)

根据原书逐小节记录落音位置、弦位、品位和时值，再从保存的谱文件逐项读回。28 小节共有 **391 个音和 2 个休止符**，均与核对表一致。最终版含 351 处左手指法、349 次拨弦方向和 42 处连奏技巧。其中 30 次拨弦方向按周六的 *simile* 延续。周一第 3 小节第 3 个音在录音中仍难以单独辨认，按印刷谱保留③弦第 16 品。

## 用技能转换其他章节

[转谱技能](skills/guitar-tab-to-gp/SKILL.md)要求每写完一小节就回到原页独立复读，记录差异。跨小节的连奏要等读到目标音后再核对两端。导出后通读整份乐谱，逐行检查[休止符、间距和附点](skills/guitar-tab-to-gp/references/layout-audit.md)，再在编辑器中对照上一行核对末行宽度，最后逐项核实复查记录。可选的录音复听安排在两次读谱之后。[项目操作指南](skills/guitar-tab-to-gp/references/365togp.md)列出了命令与参数。可将技能目录复制到个人 Codex 技能目录，在新会话中调用。

```powershell
$skills = Join-Path $HOME '.codex/skills'
New-Item -ItemType Directory -Force -Path $skills | Out-Null
Copy-Item -Recurse -Force .\skills\guitar-tab-to-gp -Destination $skills
```

> 使用 `$guitar-tab-to-gp`，只读我指定的 PDF。先建立全书页码与乐句索引，挑一条密集乐句和一种新技巧做样张。确认后按周转换，保留中文标题，每周交付一份 `week_NN final.gp`、核对记录和待确认位置。

本次只核对了第 9 周。其他 51 周尚未验证。遇到多声部、不同调弦、推弦或新节奏型，需要先检查数据结构和导出器能否保留这些信息。

## 本地重建第 9 周

以下命令从仓库根目录运行，使用 Windows PowerShell、Python 3.11 和 Node.js。重建示例只需要仓库内的核对表和标题文件。已有虚拟环境时可跳过第一行。

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" -m venv .venv
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $py -m pip install PyGuitarPro==0.11 "pytest>=8"
npm.cmd install --prefix work/gp-tools --ignore-scripts --no-audit --no-fund @coderline/alphatab@1.9.0 fflate@0.8.2
$wk = 'examples/week09'
$out = 'work/rebuilt'
$export = 'skills/guitar-tab-to-gp/scripts/to_gp.cjs'
& $py "$wk/build.py" --out $out
node $export "$out/week09_fingered.gp5" "$out/week_09 final.gp" 4 --exercise "$wk/zh-CN.json"
node $export "$out/week09_astra.gp5" "$out/week09_astra.gp" 4 --exercise "$wk/zh-CN.json"
& $py -m pytest -q tests/test_week09_astra.py
Get-FileHash -LiteralPath "$out/week_09 final.gp", "$wk/week_09 final.gp"
```

[示例构建脚本](examples/week09/build.py)先生成使用 ASCII 标题的 GP5 中间文件，避免不同系统对中文编码的解释不一致。[导出脚本](skills/guitar-tab-to-gp/scripts/to_gp.cjs)再将[中文标题](examples/week09/zh-CN.json)写入原生 `.gp` 压缩包中的 GPIF。[测试](tests/test_week09_astra.py)按播放顺序读取两种格式。[打印脚本](examples/week09/practice.py)的依赖与命令见项目操作指南。

## 从原书开始

本次使用的 2011 年扫描版中，印刷页 22、23 对应从零开始计数的 PDF 索引 28、29。其他版本要重新定位。先用 `& $py -m pip install -r requirements.txt` 安装扫描处理依赖。

- [渲染页面](src/render.py)和[切分谱行](src/segment.py)生成高清局部图。
- [数字识别](src/tab_reader.py)和[差异核对](src/reconcile.py)辅助查错。密集连线、两位数和跨弦仍需对照原页复查。
- [乐句校验](src/phrase_schema.py)、[乐理检查](src/tabcheck.py)和[GP5 写入](src/build_gp5.py)处理已复核的数据。

原书整页、录音和工作缓存保留在本地。项目沿用原仓库 README 中的 MIT 代码许可声明。原书、示例乐句及局部截图的权利归相应权利人所有。
