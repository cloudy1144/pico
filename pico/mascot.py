"""Pico 吉祥物的 16×16 像素格子：启动界面、scripts/render_mascot.py 出的 PNG 都读这一份。

格子和主站 web/lib/pixel.ts 里的 `pico`、`pico-blink` 是同一张：一个字母一种颜色，`.` 是透明。
改形象时两边一起改。
"""

PAL = {
    "K": (0x2A, 0x29, 0x25),  # 描边
    "T": (0x1F, 0x7A, 0x5A),  # Pico 绿：机身
    "t": (0x9F, 0xD8, 0xBC),  # 薄荷：眼睛、光标、天线灯
    "D": (0x12, 0x3A, 0x2E),  # 屏幕
    "P": (0xFF, 0xB3, 0x8A),  # 杏桃：腮红
    "W": (0xFF, 0xFF, 0xFF),
}

# 一台会走路的小终端：天线头上一颗灯，屏幕就是脸，嘴是光标 `_`
PICO = [
    ".......KK.......",
    "......KttK......",
    "......KttK......",
    ".......KK.......",
    "..KKKKKKKKKKKK..",
    ".KTTTTTTTTTTTTK.",
    ".KTKKKKKKKKKKTK.",
    ".KTKDDDDDDDDKTK.",
    ".KTKDtDDDDtDKTK.",
    ".KTKDtDDDDtDKTK.",
    ".KTKPDDDDDDPKTK.",
    ".KTKDDDttDDDKTK.",
    ".KTKKKKKKKKKKTK.",
    ".KTTTTTTTTTTTTK.",
    "..KKKKKKKKKKKK..",
    "...KK......KK...",
]

# 眨眼：眼睛只剩一条线，天线灯和光标灭掉（和 PICO 交替就是在“想”）
PICO_BLINK = [
    ".......KK.......",
    "......KDDK......",
    "......KDDK......",
    ".......KK.......",
    "..KKKKKKKKKKKK..",
    ".KTTTTTTTTTTTTK.",
    ".KTKKKKKKKKKKTK.",
    ".KTKDDDDDDDDKTK.",
    ".KTKDDDDDDDDKTK.",
    ".KTKDttDDttDKTK.",
    ".KTKPDDDDDDPKTK.",
    ".KTKDDDDDDDDKTK.",
    ".KTKKKKKKKKKKTK.",
    ".KTTTTTTTTTTTTK.",
    "..KKKKKKKKKKKK..",
    "...KK......KK...",
]
