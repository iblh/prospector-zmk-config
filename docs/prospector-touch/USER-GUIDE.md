# Prospector Touch / Charybdis Mini 使用指南

## 当前套件与刷写目标

T5-17 是一组成套的本地构建候选，尚未刷入实机验收。三份文件各自只刷到对应主控：

| UF2 | 刷写目标 | 主要配置 |
|---|---|---|
| `prospector-dongle-t5-17-luoshu.uf2` | Prospector Dongle | 输入层改名 LUOSHU、导航键重排、FN入口精简；保留USB Studio、触屏与配对设置 |
| `prospector-left-t5-17-peripheral.uf2` | 左侧键盘主控 | 左侧BLE外设；不定义中央键图 |
| `prospector-right-t5-17-angle25.uf2` | 右侧键盘主控 | 800 CPI、ATT3、8ms、顺时针25°；无诊断插桩 |

保留Dongle回退文件 `prospector-dongle-quick-find-caps.uf2`。T5-17右侧SHA与先前的25°日用固件完全一致，左侧SHA也与先前link-test固件完全一致，因此不需要为左右外设改名重复刷写。T5-17 Dongle改变键图，不会清除BLE配对；不要清设置或刷Bootloader。

左右主控快速双击Reset进入NICENANO；Dongle可从触屏上滑 DEVICE → FLASH，再按屏幕提示双重确认。macOS示例（按目标替换文件）：

```bash
cp -X '/Users/paul/Workspace/Lab/prospector-pro/firmware/build/prospector-dongle-t5-17-luoshu.uf2' /Volumes/NICENANO/
```

只把Dongle UF2刷到Dongle、left UF2刷到左半、right UF2刷到右半。刷写后等待自动重启；Dongle经USB接主机，左右经BLE连Dongle。当前槽位K1=右侧、K2=左侧。无需在macOS蓝牙设置里配对左右半。

## 触屏与 ZMK Studio

- 左右滑动：Classic / Field / Operator 状态外观循环。
- 下滑：手动背光亮度页；上滑：设备页、输入模式、USB Studio解锁和双重确认刷机入口。
- 触屏外观与输入模式分开。设备页的 INPUT MODE 可切换 MAC / WIN / GAME；模式启动默认为 MAC，需按当前主机手动选择。
- 查看键图：USB连接 Dongle，在 ZMK Studio 选择 USB 设备；提示 Device Locked 时，在触屏设备页解锁 USB EDITOR。随后按物理分体布局选择 MAC、WIN、GAME、LUOSHU、SYM、FN、SLOW 或 SCROLL。
- 查看键位不要保存编辑。一次只连接一个 Studio/KeyPeek 客户端。

## 手指放置与主层

坐在键盘前，以屏幕方向为前方。主键区每侧6列；左右手之间用 `|` 分开。拇指簇从左到右：

```text
[左外 鼠标左键] [左中 Space / FN] [左内 鼠标右键] | [右内 Enter / SYM] [右外 Backspace / LUOSHU]
```

MAC/WIN使用Dvorak字母输出，主机输入源保持QWERTY；GAME使用标准QWERTY。MAC/WIN 的 Command/Ctrl 组合也保持Dvorak映射，不会切换成QWERTY字母。

```text
MAC / WIN
 ESC    '    ,    .    P    Y  |  F    G    C    R    L   BSPC
 TAB    A    O    E    U    I  |  D    H    T    N    S   ENTER
 SHIFT  ;    Q    J    K    X  |  B    M    W    V    Z   SHIFT

GAME
 ESC    Q    W    E    R    T  |  Y    U    I    O    P   BSPC
 TAB    A    S    D    F    G  |  H    J    K    L    ;   ENTER
 SHIFT  Z    X    C    V    B  |  N    M    ,    .    /   SHIFT
```

## Home-row modifiers 与延迟

MAC左手A/O/E/U按住分别为Command/Alt/Shift/Ctrl，右手H/T/N/S按住分别为Ctrl/Shift/Alt/Command。WIN对应左手Ctrl/Alt/Shift/Win、右手Win/Shift/Alt/Ctrl。轻点仍发字母。

T5-17保留社区常见的双手位置限制：左手修饰键只允许右手键触发按住行为，右手反之；同时采用 `require-prior-idle-ms=250`、`tapping-term-ms=280`、`quick-tap-ms=175`。连续输入时，最近250ms有普通按键会优先解析为字母，减少字母等待与误触；停顿后刻意按住仍可触发修饰键。它没有消除双用途键的所有歧义，尤其单手连续按键、长时间停顿后的第一个字母仍需实测。

这种位置限制和“timeless home-row mods”思路是ZMK社区常见的折中，不需要把Command/Shift搬到难按的FN层；专用拇指修饰键、one-shot修饰键和双键combo也是常见替代，各有学习成本或占位。本候选只调整判定窗口，不改手势和修饰键位置。

## 临时功能层

所有主层层切换均为按住进入、松开返回。Layer数值用于固件内部；触屏输入模式用设备页选择。

| 层 | 入口 / 用途 |
|---|---|
| LUOSHU（3） | 右外拇指按住；数字、方向与编辑快捷键。名取“洛书”九宫数字与方位之意 |
| SYM（4） | 右内拇指按住；符号层 |
| FN（5） | MAC/WIN左中拇指按住；GAME右外拇指按住 |
| SLOW（6） | 按住FN，再按左外拇指；降低指针速度，不滚页面 |
| SCROLL（7） | 按住FN，再按右外拇指；滚动页面 |

LUOSHU按你的方向要求重排：原COPY位置变为↑，原UP位置变为↓，原DOWN位置变为←，原RIGHT位置仍为→（在↓右边）；复制快捷键移到原LEFT位置。数字区和其它编辑键保持原位置。

```text
LUOSHU导航区（左手）
                 ↑（原COPY位置）
       COPY（原LEFT）  ←（原DOWN）  ↓（原UP）  →（原RIGHT）
```

右手仍是数字区；三行数字分别为7–9、4–6、1–3，底行另有0。LUOSHU中的UNDO/CUT/COPY/PASTE/REDO会发出当前系统对应的明确快捷键。

FN主区保持F1–F12、Caps Lock、键盘背光减/增、媒体上一首/播放/下一首/静音/音量减/增，以及数字1–0。FN最左外键是SLOW；最右外拇指是SCROLL。FN仅留MAC快捷选择，不提供WIN/GAME快捷键；需要Windows或游戏模式时，在触屏设备页的INPUT MODE里选择。

### LUOSHU（3）完整键位

```text
ESC  UNDO CUT  UP   PASTE REDO | +   7  8  9  *  BSPC
TAB  COPY LEFT DOWN RIGHT ALL  | -   4  5  6  =  ENTER
SHIFT HOME PGDN PGUP END DEL   | /   1  2  3  .  0
拇指：透明 透明 透明 ENTER 透明
```

### SYM（4）完整键位

```text
ESC   !    @    #    $    %    | ^    &    *    (    )    BSPC
TAB   `    <    >    =    _    | -    +    [    ]    \    ENTER
SHIFT ~    '    "    ;    :    | PIPE /    {    }    ?    RSHIFT
拇指：透明 透明 透明 透明 透明
```

### FN（5）完整键位

```text
F1    F2    F3    F4    F5    F6   | F7    F8    F9    F10   F11   F12
MAC   TRNS  TRNS  CAPS  BL-   BL+  | PREV  PLAY  NEXT  MUTE  VOL-  VOL+
SHIFT 1     2     3     4     5    | 6     7     8     9     0     RSHIFT
拇指：SLOW  TRNS  TRNS  TRNS  SCROLL
```

`TRNS`表示透明，继续使用当前MAC/WIN/GAME层该物理位置的键。`BL- / BL+`控制键盘背光，LCD亮度仍从触屏亮度页调节。`MAC`键可直接返回MAC输入模式；WIN/GAME需从触屏设备页选择。

## 鼠标、拖拽与滚动

- MAC/WIN：左外拇指是鼠标左键；按住并滚球可拖动/拖选。左内拇指点按是鼠标右键。
- 滚动：按住Space/FN，再按右外拇指进入SCROLL，滚球；该入口改到另一只手，避免左手拇指同时挤按两键。松开任一键返回。
- 精细指针：按住Space/FN，再按左外拇指进入SLOW；只降指针速度，不滚动。
- GAME的鼠标键仍按现有GAME层绑定操作；切换输入模式不会改LCD布局。

## 最简实机验收

刷入T5-17后，先逐项试：左右自动连接与断电重连；MAC输入字母及Command快捷键；AOEUHTNS快速输入、停顿后输入、跨手Command/Shift组合；触屏选择WIN/GAME；LUOSHU指定四个方向与COPY；FN的Caps、媒体/音量/背光；Space+右外SCROLL方向；左外拖拽；Studio查看八层。Build PASS不代表这些实机项目已通过；逐项验收后再决定是否替代回退版。
