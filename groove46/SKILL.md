---
name: groove46
description: 把中文唱片、NFC 标签外壳或 PCB 盒需求转换成嘉立创专业版异形装饰板、独立 FPC 铭牌和树脂 STL，做装配干涉、打样券条件、报价完整性与可选的编辑器 DRC 和 Gerber 验证。适用于无源结构打样，不设计有源电路或 NFC 天线。
---

在当前任务的可写目录输出，每轮用新目录。脚本路径相对本技能目录。运行前用同一个 Python 3.12 解释器安装 requirements.txt。

1. 把用户描述整理成一句包含尺寸和约束的中文，先与原话核对。支持「Groove46 唱片」「NFC 外壳 直径32mm」「PCB盒 60×40mm」。矩形尺寸指板，圆形尺寸指板直径，单位 mm。可追加「壁厚1.6mm，5片，不拼板，本月已用1次」。唱机固定 46，外壳默认壁厚 1.6。未说明用券次数就留空。对自由文本中单位、内外径、部件或券条件的歧义先澄清，禁止悄悄丢掉要求。
2. 运行 `python -X utf8 scripts/groove.py "整理后的需求" --out <新目录>`。有整批报价时追加 --prices，JSON 键为 pcb、fpc、print、shipping、tax，单位元，缺项为 null。不要自行假设市场价。保留原话，并逐项比较 report.json 的 spec，未识别条件单列待复核。
3. 检查 report.json 的 models、fit、coupon、quote。唱片扫角 -35° 到 +5°，其余做静态装配。任何正相交超出数值容差即停止打样建议。NFC 是外贴标签，盒与 NFC 案例的 Badge 为独立样件。所有结果为名义结构，实物配合和射频性能另测。
4. 3D 按机电、名义壁厚 >0.8、存在的孔径均 >1.5、最多两模型、X 树脂、不打磨逐项预检。盲槽底、过渡处、局部最薄壁及平台机电分类需复核。PCB 单片不拼，两边分别不超过 100 mm、同版 5 片、当月此前使用少于 2 次。FPC 不套硬板券。PRECHECK 仅为输入条件通过，UNKNOWN 缺资料，FAIL 列失败字段。避免将缺价报成零或擅自抵扣。
5. 本机有专业版时，用 `python -X utf8 scripts/eda.py <工程.eprj3> Record --out <新证据目录> --headless`。板名按工程替换为 NFC、Box 或 Badge。仅校验格式用 --format-only。doctor 断开且系统缺 WMIC 时，先保存并退出旧客户端，再从同一普通权限终端加 --launch 启动。全在线需在客户端切至半离线。保留原工程，优先操作副本。
6. 核对 result.json 中 passed、captured、saved 及 archive.json 的图层。唱片再执行 `python scripts/audit46.py <证据目录>/Review.zip`。交付时分列原始输入、参数、文件路径、DRC、CAM、缺价、未验项。没有真实返回就标为未验证。只做到核价，不提交、不付款。
