# STM32F103C8T6 换成 ESP32-S3：迁移 7 根接口信号并校验固件引脚

#嘉立创EDA AI生态热身赛

手里有一块 STM32F103C8T6 控制板，面板按键、指示灯和测试线都已经做好了。现在想改用 ESP32-S3。能不能让原来的线束继续插在 J1 上，让调试串口照常回话，两路 PWM 仍能独立调光？

我们用一张七针接口页完成这次练习。仓库提供旧图和目标参考图。你可以先让 Agent 只看旧图提出方案，再揭开目标图核对。最后故意给 PWM 写错一个数字，看校验器能否指出具体信号。前半程只需电脑。

## 第一步 · 打开工程，找到三份材料

下载[项目仓库](https://github.com/11Wang07/stm32-eda-firmware-agent)并解压，或用下面的命令克隆。在 Codex 中打开含有 README.md 和 .agents 的仓库根目录，新建对话。电脑安装 Python 3 即可跑离线测试，无需安装第三方 Python 包。

```shell
git clone https://github.com/11Wang07/stm32-eda-firmware-agent.git
cd stm32-eda-firmware-agent
python --version
```

| 材料 | 你要用它回答什么问题 |
| --- | --- |
| [旧板接口图](../examples/c8-to-s3/source.sch)和同目录 source-cache.lib | 原来每个 J1 针脚接到哪里？ |
| [新板参考图](../examples/c8-to-s3/target.sch)和同目录 target-cache.lib | 换主控后，相同网络落到模组哪个焊盘？ |
| [新板固件](../examples/c8-to-s3/s3_demo/s3_demo.ino) | 串口、按键、LED 和 PWM 最终使用哪个 GPIO？ |

## 第二步 · 让 Agent 先问你，再分配 GPIO

把下面一段发给仓库里的 Codex 会话：

> $stm32-eda-migrate 请先只读 examples/c8-to-s3/source.sch 和它的缓存符号库。我要将 U1 换成 ESP32-S3-WROOM-1-N8，沿用 J1。请从图中读出七个网络，列出能确定的连接，以及图上看不出的使用条件。先向我核实串口数量与方向、普通输入输出数量、PWM 频率和通道数、电平、下载口和连接器针序。等我确认再分配引脚。

读者可以直接回复下面这份设计要求。尤其要说明“两个 PWM”究竟是同频独立占空比，还是两路频率也要独立，答案会影响固件配置。

> J1 针序固定，接口为 3.3 V。要一路 115200 8N1 全双工串口，两个按键输入（上拉、按下为低），一个初始化后熄灭的高有效 LED 输出。两路 PWM 同为 1 kHz，占空比分别从 25% 和 75% 开始，运行时要能交换。应用串口走 UART1，留 GPIO19/20 给原生 USB。请给出旧焊盘、目标 GPIO、目标模组焊盘和对端针号。

## 第三步 · 按线束画新接口页

在旧工程副本中保留 J1 和网名，在新页放置与订货号匹配的模组符号。先连串口发送这根线，再用同样方法完成其余六根。模组的 GPIO 编号、焊盘号和连接器针号是三个独立字段。

```text
旧板   U1.PA9    （LQFP48 第 30 脚）── DBG_TX ── J1.1 ── 转串口适配器 RX
新板   U1.GPIO17 （模组第 10 焊盘） ── DBG_TX ── J1.1 ── 同一根线
```

| J1 针 | 网络 | STM32 引脚 / 焊盘 | ESP32-S3 GPIO / 模组焊盘 |
| --- | --- | --- | --- |
| 1 | DBG_TX | PA9 / 30 | GPIO17 / 10 |
| 2 | DBG_RX | PA10 / 31 | GPIO18 / 11 |
| 3 | KEY1 | PB0 / 18 | GPIO4 / 4 |
| 4 | KEY2 | PB1 / 19 | GPIO5 / 5 |
| 5 | LED_EN | PB12 / 25 | GPIO6 / 6 |
| 6 | PWM_A | PA0 / 10 | GPIO7 / 7 |
| 7 | PWM_B | PA1 / 11 | GPIO15 / 8 |

要在嘉立创 EDA 专业版看参考答案，用**嘉立创 EDA 文件迁移助手**选择 KiCad，把 target.sch 连同同目录符号库作为转换输入。转换完成后，在专业版用「文件 → 导入 → 嘉立创EDA（专业版）」打开转换结果。点亮 DBG_TX 网络，核对两端是 J1.1 和 U1 的 10 号焊盘，再逐根核对表格。若 U1 显示为空框，先确认 target-cache.lib 随图纸放在同目录。[嘉立创官方转换指南](https://prodocs.lceda.cn/cn/import-export/easyeda-pro-format-converter/)

样例符号仅画出应用接口。若要制作整板，还要根据完整模组资料设计电源、EN、启动、下载接口和天线净空，换用完整封装并完成 ERC 与 PCB 检查。[模组手册](https://www.espressif.com/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [旧 MCU 手册](https://www.st.com/resource/en/datasheet/stm32f103c8.pdf)

## 第四步 · 在固件里追踪两根线

> 请打开 s3_demo.ino，从 J1.1 追踪到串口初始化，再从 J1.7 追踪到 PWM 初始化和交换占空比命令。逐项指出代码使用的编号，核对它与原理图的关系。

检查第一处时，应看到 `Serial1.begin(115200, SERIAL_8N1, DBG_RX, DBG_TX)`。参数顺序是 RX、TX，所以传入的是 GPIO18、GPIO17。照抄接口表的 TX、RX 顺序会把方向调反。

检查第二处时，J1.7 对应模组焊盘 8，程序里的 `PWM_B` 要写 **15**。在 Arduino-ESP32 3.x 示例中，`ledcAttach(PWM_B, 1000, 8)` 选择 1 kHz 和 8 位分辨率；初始写入 192，收到字符 S 后写入 64。另一条 PWM 同时向相反方向切换。这样可以通过波形辨认两条线。

## 第五步 · 故意写错一次，观察失败发生在哪里

在仓库根目录执行：

```shell
python examples/c8-to-s3/verify.py
python examples/c8-to-s3/verify.py --fault
```

第一条实际输出：

```text
PASS: 7 source and target nets, connector pins, package pads and firmware GPIOs
```

第二条只在内存中将 PWM_B 从 GPIO15 改成 GPIO7，模拟复制上一行初始化代码时漏改引脚。实际输出：

```text
FAIL: PWM_B: firmware GPIO mismatch
```

如果自己的改版出现同类报错，沿着 **J1.7 → PWM_B → 模组焊盘 8 → GPIO15 → 固件常量** 找到第一处不一致。脚本读取仓库的两张 KiCad 图和固件常量；在嘉立创里改图后，需要从改过的工程重新导出网表，逐网比对，原脚本的通过记录只适用于它读取的文件。

## 第六步 · 用实板回答静态检查回答不了的问题

准备引出以上 GPIO 的 ESP32-S3 开发板、3.3 V 逻辑串口适配器、按键、带限流电阻的 LED 和双通道逻辑分析仪。核对开发板丝印与原理图，适配器和分析仪与板卡共地。Arduino IDE 安装 Arduino-ESP32 3.x，选择对应板型和下载端口，烧录 s3_demo.ino。应用串口另接 J1.1、J1.2，在 115200 8N1 下发送单字符。

| 操作 | 预期现象 | 不符时先查 |
| --- | --- | --- |
| 两个按键都释放，发 `?`，再各按一个重试 | 首次返回 `KEY1=1 KEY2=1`，按下的一路变 0 | 无回复先查应用 UART 接线和共地；只有按键错误再查上拉和针号 |
| 依次发 `1`、`0` | 分别回复 ON、OFF，LED 随之亮灭 | 有回复但灯不亮时，查 GPIO6、LED 极性和限流电阻 |
| 同时测 J1.6 和 J1.7，发 `S` | 两路均为 1 kHz，25% / 75% 交换为 75% / 25% | 先确认探头顺序，再查 GPIO7 和 GPIO15 的配置 |

本例验收容差为频率 ±2%、占空比 ±3 个百分点。提交实测记录时，保存板卡型号、固件版本、串口日志，以及能看清通道名和交换前后占空比的波形。本文已复跑两项离线检查；嘉立创导入、固件编译、烧录和波形测量仍待实测。

教程编排参考立创开源硬件平台的 AI 设计教程。[参考文章](https://oshwhub.com/article/article_lbarnkya)
