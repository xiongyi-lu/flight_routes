# Airplane Route Visualization

这是一个基于 OpenFlights 数据的 Python 小项目，用来生成全球航线分布图。

当前项目的核心脚本是 `plot_routes.py`。它会读取 `airports.dat` 和 `routes.dat`，筛选出可用机场与有效航线，再结合 `10m_physical` 中的 Natural Earth 底图数据，用 `matplotlib` 与 `cartopy` 生成三种不同风格的全球航线可视化成品，并额外导出一份多页 PDF 展示文件。

## 项目结构

```text
airplane/
|- plot_routes.py        # 主脚本，读取数据并绘图
|- airports.dat          # 机场数据
|- routes.dat            # 航线数据
|- readme.md             # 项目说明
`- 10m_physical/         # Natural Earth 底图数据，绘图时会读取
```

## 功能说明

脚本主要分为三个步骤：

1. 读取机场数据
2. 读取航线数据并匹配起点、终点机场
3. 叠加真实世界底图并绘制航线和机场散点图
4. 生成三种不同版式的成品图并导出 PDF

具体行为如下：

- 从 `airports.dat` 中读取机场 ID、名称、纬度、经度
- 跳过机场 ID 缺失、经纬度缺失或类型不是 `airport` 的记录
- 从 `routes.dat` 中读取起点机场 ID 和终点机场 ID
- 跳过机场 ID 缺失、机场不存在或格式不合法的航线记录
- 读取 `10m_physical` 中的海洋、陆地和海岸线 shapefile 作为底图
- 将所有有效航线画成半透明大圆航线
- 将参与航线绘制的机场画成高亮散点
- 计算 Top hub、航线长度分布、机场国家分布等摘要指标
- 最终输出 3 张 PNG 和 1 份 PDF

## 数据文件说明

### `airports.dat`

该文件提供机场基础信息，脚本当前实际使用的字段有：

- `Airport ID`
- `Name`
- `Latitude`
- `Longitude`
- `Type`

其中：

- `Airport ID` 用于与 `routes.dat` 建立关联
- `Latitude` 和 `Longitude` 用于确定机场位置
- `Type` 用于过滤掉 `station`、`port` 等非机场记录

### `routes.dat`

该文件提供航线关系，脚本当前实际使用的字段有：

- `Source airport ID`
- `Destination airport ID`

其中：

- 起点机场 ID 对应第 4 列
- 终点机场 ID 对应第 6 列

只要这两个机场 ID 能在 `airports.dat` 中找到对应机场，并且机场带有有效经纬度，就可以用于绘图。

## 运行环境

- Python 3.10+
- `matplotlib`
- `cartopy`

可用下面的命令安装依赖：

```bash
pip install matplotlib cartopy
```

## 运行方式

在项目根目录执行：

```bash
python plot_routes.py
```

执行成功后，脚本会：

- 在终端打印机场和航线的统计信息
- 在项目根目录生成以下文件：
- `flight_routes_variant_a.png`
- `flight_routes_variant_b.png`
- `flight_routes_variant_c.png`
- `flight_routes_showcase.pdf`
- 额外保留一张兼容旧流程的 `flight_routes.png`

## 输出结果

当前会输出三种风格版本：

- `A | Poster Dashboard`
  主地图配合右侧分析面板，更适合课程海报或作业展示
- `B | Neon Network`
  赛博科技风，更强调视觉冲击力和炫技感
- `C | Analytical Atlas`
  偏学术报告风格，更适合课堂汇报或书面展示

这些图像共同具备以下特征：

- Robinson 投影地图
- Natural Earth 底图
- 半透明大圆航线
- 枢纽机场高亮
- 配套的统计图表面板
- 统一排版标题、说明文字和数据来源

这意味着它既能展示全球航线密度，也更接近课程作业中“主视觉 + 分析面板”的完整信息可视化作品。

## 关于 `10m_physical`

项目中的 `10m_physical/` 目录是一套 Natural Earth 地理底图数据。当前版本的脚本会直接读取其中的以下图层：

- `ne_10m_ocean.shp`
- `ne_10m_land.shp`
- `ne_10m_coastline.shp`

这些图层共同构成航线图的地图背景。

## 脚本输出的统计信息

脚本执行结束后会输出类似以下统计内容：

- 载入的机场数量
- 被跳过的机场数量
- 成功绘制的有效航线数量
- 参与航线的机场数量
- 因缺少机场 ID 被跳过的航线数量
- 因机场不存在被跳过的航线数量
- 因格式错误被跳过的航线数量

这些信息有助于判断数据清洗是否符合预期。

## PDF 导出

脚本会额外生成 `flight_routes_showcase.pdf`，其中包含：

- 第 1 页：方案 A
- 第 2 页：方案 B
- 第 3 页：方案 C

这样可以直接用于课程提交、打印或汇报展示。

## 后续可改进方向

- 增加更多 `10m_physical` 图层，例如湖泊、河流或地形层次
- 增加命令行参数，支持自定义输出文件名和画布尺寸
- 支持只绘制某个国家、区域或航空公司的航线
- 优化航线渲染性能，减少大规模数据绘制时的耗时
- 为重点机场或枢纽机场增加标注与图例
- 增加依赖说明文件，例如 `requirements.txt`
