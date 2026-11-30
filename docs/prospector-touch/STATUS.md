# 当前状态 — 2026-11-16

## 2026-11-29 合入决定

用户确认Charybdis Mini与TOTEM V2固件可用，并决定将T5-17源码并入firmware `main`。该决定表示接受源码集成，不等于T5-17整套UF2已逐项实机验收或可发布stable。以下未完成项仍有效：Dongle T5-17未刷实机；LUOSHU/FN/滚动/Studio及新键图需按USER-GUIDE回归；完整快捷键、双用途键误触和长时间稳定性尚未逐项确认。已单独确认的触屏映射、PWM调光与左右BLE连接按下表保留。

## 当前设备与候选

用户已确认左右外设能连接，Dongle触屏和基础模式已工作。T5-17是本地构建候选，不代表实机验收或正式stable；不改BLE配对数据。

| 项目 | 证据与状态 |
|---|---|
| 当前已用基线 | Dongle T5-16 quick-find-caps、右侧日用25°；保留为回退 |
| T5-17 Dongle | Build PASS；LUOSHU导航层、指定箭头重排、FN移除WIN/GAME快捷切换、保留双手home-row mods；UF2范围核验通过；未刷实机 |
| T5-17 左侧 | Build PASS；新生成左侧外设UF2；与先前link-test固件字节相同；未单独实机刷写验收 |
| T5-17 右侧 | 复用T5-16已构建的25°UF2；800CPI / ATT3 / 8ms / 顺时针25°；范围核验通过 |
| 输入模式切换 | MAC/WIN/GAME可从触屏设备页选择；FN只保留MAC快捷入口 |
| Home-row mods | 保留Command/Shift在home row；使用双手位置限制、280ms tapping term、175ms quick-tap、250ms prior-idle。静态键图断言通过；实机延迟和误触待测 |
| LUOSHU显示 | 物理键图名LUOSHU，状态栏缩写LUO。方向：原COPY→上，原UP→下，原DOWN→左，原RIGHT保持在下的右侧；COPY移到原LEFT位置 |
| 输入模式与设备页测试 | `test_input_modes.py`、`test_device_service.py`在Docker builder中均PASS；macOS本机C harness仍因Xcode license未接受而无法编译，未代用户接受 |
| USB Studio | 先前有USB连接/锁提示验收；T5-17需重新确认布局名、解锁及查看 |
| KeyBeacon / 桌面遥测 | 暂不开发 |

## 接下来验收

1. 先刷Dongle T5-17；确认屏幕、左右连接、Studio布局查看和触屏输入模式选择正常。
2. 试LUOSHU四向和COPY，FN Caps/背光/音量/媒体，以及FN+右外SCROLL。
3. 重点用真实打字测试AOEUHTNS：连续输入、停顿后首字、单手连按、跨手组合Command/Shift；记录字母延迟和误触修饰键情况。
4. 若Dongle验收通过，再决定是否刷左侧；左侧镜像文件与旧link-test字节一致。右侧T5-17与现用25°固件完全相同，无需仅为改名重刷。
5. 进行鼠标左/右键、拖拽、纵/横向滚动和断电重连回归。Build PASS、BLE连接、HID和长期稳定分别记录。

## 仓库清理

- `firmware/build/`保留T5-17三份固件、当前Dongle回退、RC1包及说明；右侧T5-17与先前25°镜像SHA相同，未留重复副本；生成配置和编译缓存已删除。
- `.local-artifacts/history/`中的历史UF2二进制已移除，日志、JSON及压缩构建证据保留；CI #39911723815的原始基准包不动。
- `__pycache__`与`.DS_Store`已删除。两个仓库的已有未提交源码改动均保留，未reset、未提交。

[版本清单](releases/T5-17/README.md) · [使用指南](USER-GUIDE.md) · [开发指南](DEVELOPMENT.md)
