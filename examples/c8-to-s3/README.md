# 将 STM32F103C8T6 的七根应用信号移植到 ESP32-S3

这个用例给一块 3.3 V 控制板换主控。外部设备仍插在原来的 J1，串口线序、按键极性、LED 有效电平和两路 PWM 的用途都要保留。选用 ESP32-S3-WROOM-1-N8 模组，应用串口走 UART1，将 GPIO19/20 留给原生 USB 调试。旧板 SWD 的调试功能由新平台的下载调试接口接替。

### 给智能体的任务

> 读取 source.sch 和同名缓存符号库。先列出需要我确认的事项：J1 针序是否固定，串口的方向和参数，几个普通输入和输出，按键上下拉和 LED 极性，两路 PWM 的频率与占空比能否独立设置，供电、地和下载接口如何接。确认后把 U1 的应用接口改接到 ESP32-S3-WROOM-1-N8，保留网络名和 J1 针序，同步修改目标固件，并逐网比对。请把尚需实测的项目列出来。

本例的已确认输入如下。针号按器件封装计，TX/RX 方向以主控为准。

| J1 | 网络 | STM32 引脚（焊盘） | ESP32-S3 GPIO（模组焊盘） | 条件 |
| --- | --- | --- | --- | --- |
| 1 | DBG_TX | PA9（30） | 17（10） | 接适配器 RX，115200 8N1 |
| 2 | DBG_RX | PA10（31） | 18（11） | 接适配器 TX，同上 |
| 3 | KEY1 | PB0（18） | 4（4） | 上拉，按下接地 |
| 4 | KEY2 | PB1（19） | 5（5） | 上拉，按下接地 |
| 5 | LED_EN | PB12（25） | 6（6） | 高有效，初始化后灭 |
| 6 | PWM_A | PA0（10） | 7（7） | 1 kHz，初始 25% |
| 7 | PWM_B | PA1（11） | 15（8） | 1 kHz，初始 75% |

### 复现原理图与固件一致性测试

1. 对照 [source.sch](source.sch) 和 [target.sch](target.sch)。文件采用 KiCad 旧版原理图格式，各自配有同名 `-cache.lib`。两张图仅绘制应用接口页，简化符号只列出参与测试的脚。用于嘉立创专业版时还需在目标工程中核实导入结果、完整器件、封装和 ERC；当前未提供原生 .eprj3。
2. 在仓库根目录用 Python 3 运行以下命令。脚本从两张图上的导线端点、网络标签、符号引脚和焊盘读取实际连接，并对照目标固件的 GPIO 常量。解析器仅覆盖本例图纸的方向与布线形式。

   ```shell
   python examples/c8-to-s3/verify.py
   python examples/c8-to-s3/verify.py --fault
   ```

   第一条应输出 `PASS: 7 source and target nets, connector pins, package pads and firmware GPIOs` 并返回 0。第二条在内存中让 PWM_B 错用 PWM_A 的 GPIO7，应输出 `FAIL: PWM_B: firmware GPIO mismatch` 并返回 1。可通过修改图纸副本、交换 J1 的 TX/RX 两根线，进一步验证接线错误能否被发现。

### 上板验收步骤（待实测）

使用具备完整供电、EN/启动电路和下载接口的匹配开发板。对照开发板原理图核实表中 GPIO 均已引出且空闲。按 GPIO 名接线，模组焊盘号不能直接当成开发板排针号。使用 3.3 V 逻辑串口并共地，LED 配限流电阻，两路 PWM 接逻辑分析仪。自制底板另需完成供电瞬态、去耦及天线净空设计。[乐鑫模组数据手册](https://www.espressif.com/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) · [ST 芯片数据手册](https://www.st.com/resource/en/datasheet/stm32f103c8.pdf)

使用 Arduino IDE 和 Arduino-ESP32 3.x，选择与开发板匹配的 ESP32-S3 板型和下载端口，打开并烧录 [s3_demo.ino](s3_demo/s3_demo.ino)。另在接 J1 的串口适配器上发送单字符：

- 发 `?`，释放两个按键应返回 `KEY1=1 KEY2=1`，分别按下时对应值变为 0。
- 发 `1`、`0`，分别检查 `ON`、`OFF` 回复与 LED 实际状态。
- 复位后记录 PWM_A、PWM_B 的波形，再发 `S`。应收到 `SWAPPED`，两路占空比由 25% / 75% 变为 75% / 25%。频率容差 ±2%，占空比容差 ±3 个百分点。

离线测试覆盖引脚连接和代码分配。固件构建、下载、示波测量、嘉立创导入和整板功能仍待对应环境验证。
