# 巨魔颅骨巷 · Trollskull Alley

**作者　浮生**

在深水城北区逛一条会随天气变化的街巷。清晨能看到送货车和刚晾起的衣服，黄昏有热食摊，雨夜能看到石板路上的灯影。点进店里，可以换楼层，也可以站在门口看陈列。

An unofficial, fan-made Blender diorama and offline WebGL 2 viewer. Explore four weather scenes, seven shops with fifteen interiors, and a five-level manor. The interface is in Simplified Chinese.

**[下载可编辑的 Blender 工程](https://github.com/samleisaac/trollskull-alley/raw/refs/heads/main/assets/trollskull-alley.blend)** · [下载源码和资源](https://github.com/samleisaac/trollskull-alley/archive/refs/heads/main.zip) · [许可与署名](ASSETS.md)

![巨魔颅骨巷，黄昏鸟瞰](docs/images/district.png)

## 只想逛街

下载并解压仓库，进入有 `build.py` 的目录，使用 Python 3.10 或更新版本运行下面的命令。默认打包使用仓库内的资源，只依赖 Python 标准库。

```sh
python build.py
```

双击生成的 **`dist/trollskull-alley.html`**，就能离线浏览。只需分享这个 HTML 文件。浏览器需要支持 WebGL 2 和 DecompressionStream，建议使用较新的 Chrome 或 Edge。启动时无需服务器，包内包含所有开放楼层。

| 想看什么 | 操作 |
| --- | --- |
| 街区全貌 | 左键或单指旋转，右键拖动平移，滚轮或双指缩放。「复位」返回全景 |
| 同一机位的昼夜变化 | 选择「清晨」「黄昏」「星夜」或「雨夜」。雨幕可以暂停 |
| 街上的视线 | 点「街景」，用底部箭头切换 10 个观察点。拖动可转头 |
| 店铺陈设 | 点「逛店」选店，底部切换楼层，一楼用「门口看」进入顾客视角 |
| 巨魔颅骨庄园 | 「逛店」中选择庄园，可看单层、分层展开或整栋。「屋顶」可揭开塔尖与坡顶 |

| 雨夜的北街 | 书龙宝藏 |
| --- | --- |
| ![雨夜北街](docs/images/rain.png) | ![盘龙书塔和阶梯书摊](docs/images/bookshop.png) |

## 编辑街区

[组合工程](assets/trollskull-alley.blend) 含 19 个场景和 13 张内嵌纹理。四个街景共用 42 组建筑，另有 15 个店内楼层。切换 Blender 的场景选择器，找到以 `00` 开头的街景，或按店铺编号进入室内。室内以剖面展示，和街景分开加载。通路检查只做几何抽样，街景提供定点观察。

| 编号 | 店铺 | 楼层 |
| --- | --- | --- |
| T2 | 弯钉木匠店 | 前店与木作坊、画样间与起居室 |
| T3 | 蒸汽与钢铁 | 铸件铺与炉房、夫妻居所 |
| T4 | 柯瑞隆之冠 | 药铺与茶座、晾草间、弧顶温室 |
| T5 | 虎眼侦探社 | 接待室与后办公室 |
| T6 | 书龙宝藏 | 书铺与藏书廊、阅览室、修书间与私宅 |
| A1 | 赤脚板酒馆 | 炉边酒厅、客房与浴间 |
| A2 | 银梭裁缝铺 | 布料与试衣间、裁剪与刺绣间 |

![巨魔颅骨庄园整栋预览](docs/images/manor.png)

**庄园单独说明**　街景工程含庄园的外观。独立的五层庄园以预先导出的网格、俯视贴图和查看器源码收录在 [manor](manor/)，可离线使用。精细庄园的原始场景蓝图和跑团记录不随仓库发布。

## 从源码重建模型

已在 Windows 和 Blender 5.3.1 验证。将 Blender 加入 PATH，或通过 `--blender` 传入可执行文件的完整路径。

```sh
python build.py --rebuild --blender blender
```

脚本在临时工作目录运行 Blender，自底向上重建街区与商店，清理本机文件路径，再回读工程并抽查每种天候下的五条街道路线。输出写到 `dist/assets/` 和 `dist/trollskull-alley.html`。可用 `--output-dir` 更换输出目录，避免覆盖手改的成品。庄园的独立导出资源会原样打包。

| 目录 | 内容 |
| --- | --- |
| [src/base](src/base/scripts/) | 地块、楼体、屋面、街道和坐标 |
| [src/exterior](src/exterior/scripts/) | 门窗、磨损、招牌、路灯、夜空和几何编码 |
| [src/rooms](src/rooms/scripts/) | 七家店的陈设、灯光和楼板投影 |
| [src/weather](src/weather/scripts/) | 各时段的天空、植被、摊位、雨雾和通路检查 |
| [viewer](viewer/) | WebGL 2 渲染、交互、天气与室内切换 |
| [assets](assets/) | 可编辑工程和用于快速打包的场景数据 |

日常修改网页后运行 `python build.py` 即可。改动建模脚本后使用 `--rebuild`。若本机已有 Playwright 与 Chrome，可从仓库根目录运行 `node tests/browser.cjs`，检查桌面与触屏视图。测试截图保存在 `checks/`。

## 许可

- 软件采用 [MIT](LICENSE) 许可。
- 原创模型、贴图、蒙版、场景数据和预览图仅供非商业使用，采用 [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt)。详见[美术资源与第三方权利](ASSETS.md)。

这是非官方同人作品。Trollskull Alley is unofficial fan content under the [Wizards Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy). Wizards of the Coast has not approved or endorsed this project. Portions belong to Wizards of the Coast. © Wizards of the Coast LLC.
