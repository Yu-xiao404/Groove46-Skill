# Groove46 · 把一句需求变成能打开的板和能试装的零件

<p align="center"><img src="docs/board-gallery/01_DeepSeek.png" alt="Groove46 Ø46 mm 唱片设计预览（DeepSeek 款）" width="480"></p>

[**看图纸：抖音同款 GEMINI 黑金板正反面、四款 Groove46 唱片和尺寸图**](docs/board-gallery/README.md)

给出一句中文需求，在本地生成嘉立创 EDA 专业版文件夹工程、两件 STL 和一份可查证的装配、券条件与费用报告。公开唱片采用原创波形丝印，复用 46 mm 手拨唱机结构。适合无源艺术板和小型结构试样。手机读取另贴的 NFC 标签，板上没有天线、电机、喇叭或功能电路。

## 从零运行

使用 Windows PowerShell、Git 和 Python 3.12。在 Windows 上验证过 Python 3.12、NumPy 2.5.5、manifold3d 4.0.0、trimesh 5.2.5。几何生成无需登录或云端 API。

```powershell
git clone https://github.com/Yu-xiao404/Groove46-Skill.git
Set-Location Groove46-Skill
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r groove46/requirements.txt
.\.venv\Scripts\python.exe -X utf8 examples/run.py build
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
```

从 ZIP 解包时直接在含 README 的目录执行第三行起的命令。再次运行请用新目录，例如 build2。安装成 Codex 技能时，把整个 `groove46` 文件夹复制到 `~/.codex/skills/`，在新会话输入「用 $groove46 做一个直径 36 mm 的 NFC 外壳，壁厚 1.8 mm，单片 5 片，本月已用 1 次」。指定上面装好依赖的 Python 解释器。

## 三个能复现的案例

| 目录 | 硬板、装配及验收 | PCB 券预检 | 报价示例 |
|---|---|---|---|
| build/record | Ø46，中心非金属化孔 Ø4.30，68×68 底座和唱臂，41 个角度名义干涉 0 | 已用 0 次，通过 | 2026-12-17 原两件 X 树脂历史未税小计 4.69 + 1.77 = 6.46 元。整单缺价 |
| build/nfc | Ø32 无源圆片、Ø25 外贴标签占位、盒底与盖，名义干涉 0 | 已用 1 次，通过 | 虚构费用相加 1.05 元，用来测试小数运算 |
| build/box | 60×40 圆角板、盒底与盖，名义干涉 0 | 已用 2 次，拒绝 | 未录价，合计为空 |

每例打开 `Groove/Groove.eprj3`，旁边的 pcb 目录必须保持完整。板页为 Record、NFC 或 Box，另有 Badge。两个 STL 用毫米导入切片器。report.json 的 models 包括回读尺寸、体积和哈希，fit 列逐对相交体积，coupon 列逐条判定，quote 列缺项。唱片背面为 Ø30×1.05、净孔 Ø5.5 的贴纸占位。唱臂从 −35° 到 +5° 每度采样。盒盖是松配合定位盖，未设计卡扣，不保证夹紧或防水。

独立 Badge 使用 38×11 mm、圆角 1.55 mm 的单面铜图形，目标为黄色 PI、黑色字、无补强。唱机上槽深 0.35 mm，建议 FPC 厚 0.10–0.15 mm，计入胶后不超过槽深。另两例附带同版独立样件。板图只表达图层几何，须在厂家确认单层柔性工艺、覆盖膜和无焊盘图形是否接收。

## 自定义与反例

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 groove46/scripts/groove.py "PCB盒 72×48mm 壁厚1.8mm 5片 不拼板 已用1次" --out out/custom
& $py -X utf8 groove46/scripts/groove.py "NFC 外壳 直径32mm 壁厚0.8mm 5片 已用0次" --out out/thin
& $py -X utf8 groove46/scripts/groove.py "PCB盒 60x40mm" --offset 0.7 --out out/clash
```

第二条在报告中拒绝 3D 券，第三条把板横移 0.7 mm，产生正相交体积并返回退出码 2。生成器不覆盖原目录。板直径或宽×高使用 mm，NFC 支持 26–120，盒板支持宽 22–250、高 20–250，唱片固定 46。脚本按模板提取数字和关键词。复杂表达先由 Skill 归一化并核对 spec，不能推断未描述的接口、元件高度或天线。

**券规则按本项目输入预检。** 机电类、名义壁厚严格大于 0.8 mm、存在的孔径均严格大于 1.5 mm、最多两模型、X 树脂、不打磨。默认按机电结构候选、X 树脂、不打磨处理。唱机 1.2 mm 是保守设计检查值，孔按唱臂枢轴通孔 3.76 mm。仍要核对局部盲槽余厚、过渡处、平台分类和实物公差。PCB 两边均不超过 100 mm、5 片同一单板、不拼板、每月最多两次。没给本月用量时为 UNKNOWN。FPC 不套硬板券。PRECHECK 不代表已核券。

**报价采用录价汇总。** 用 `--prices examples/demo-prices.json` 试算。按本次整批费用填入 pcb、fpc、print、shipping、tax，单位元，材料项不含另列的运税。缺价填 null，零元填 0。示例的虚构价格不得用于采购。没有连接实时计价、库存或账户抵扣，也没有下单功能。

## 在专业版验板

已测试嘉立创 EDA 专业版 4.1.128。把 lceda-pro.exe 所在目录加入当前终端 PATH，保存工作后使用半离线模式。全在线无法通过 mode switch 直接切换。若 doctor 未连且自动启动报 WMIC.exe ENOENT，完全退出客户端和托盘，从同一普通权限终端执行下面的 --launch 命令。脚本直接启动客户端再查 doctor，保留系统原状。若仍未连，请检查终端与客户端权限是否一致。

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 groove46/scripts/eda.py build/record/Groove/Groove.eprj3 Record --launch --headless --out out/record
& $py -X utf8 groove46/scripts/audit46.py out/record/Review.zip
& $py -X utf8 groove46/scripts/eda.py build/record/Groove/Groove.eprj3 Badge --headless --out out/badge
& $py -X utf8 groove46/scripts/eda.py build/nfc/Groove/Groove.eprj3 NFC --headless --out out/nfc
& $py -X utf8 groove46/scripts/eda.py build/box/Groove/Groove.eprj3 Box --headless --out out/box
```

去掉 --headless 可看到编辑器。仅查文件结构使用 --format-only。format.json 中 REF_UNVERIFIABLE 是单文件无法解析工程引用的提示，脚本另核对板与工程 ID。以 result.json 的 passed、captured、saved 和 archive.json 的 ZIP 校验为准。canvas.png 是 API 画布截图。Review.zip 仅供审阅，DRC 失败时同样可能有导出文件。audit46 只支持该版本唱片的特定圆弧和钻孔格式。工厂 CAM、射频性能、实物装配、收缩与可制造性需另验。

中文乱码请使用 -X utf8。缺模块时用相同的 .venv 解释器执行 -m pip 安装。路径含空格要加双引号，输出目录需可写且尚不存在。

[技能说明](groove46/SKILL.md) · [演示分镜](DEMO.md) · [测试用例](tests/test_skill.py) · [实测记录](VERIFICATION.md)


## 人物唱片复现

人物原图不进仓库。用 `--portrait <本地图片路径>` 注入，生成白色丝印人物层（黑阻焊成品）；不给图时回退波形图案。
