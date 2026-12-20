# pico 吉祥物

三张图都以 [16×16 像素草稿](sprite.png) 为参考，各调用一次内置 `image_gen`。成图经过最近邻缩放和固定色板映射，背景均为奶白色 `#FFF9F0`。

| 文件 | 尺寸 | image_gen 调用次数 | 画面与已知瑕疵 |
| --- | --- | ---: | --- |
| [front.png](front.png) | 768 × 768 px | 1 | 正面头像。缩到 40 px 仍能辨认天线灯、屏幕脸和双脚，杏桃色腮红只剩两个小点。 |
| [working.png](working.png) | 800 × 800 px | 1 | pico 举着放大镜检查三个相连的方块，终点为绿色勾。脸仍朝正前方，视线方向主要靠放大镜的位置表达。 |
| [hero.png](hero.png) | 1440 × 960 px | 1 | README 头图。已逐字核对小写 `pico` 和终端提示符 `>_`。虚线环串起终端、审批卡、跑分柱状图、trace 纸带和 MCP 插头；其中纸带卷也容易被看成卷尺。 |

## 16×16 小图

`sprite.png`、`sprite-blink.png` 由 [`scripts/render_mascot.py`](../../scripts/render_mascot.py) 画出，格子和主站 `web/lib/pixel.ts` 里的 `pico`、`pico-blink` 是同一张，改形象时两边一起改。

```bash
uv run python scripts/render_mascot.py
```
