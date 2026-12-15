---
name: metal-hex-topological-modeling
description: Use for metal hexagonal photonic-crystal waveguides on quartz (金属石英直波导、金属六边晶格、边对边面端口), including AB/BA/A-air layouts, tapered or fork probes, parameter previews and CST geometry builds.
---

# 金属六边晶格直波导

按探针选模板：

- AB、BA 或 A—空气直波导，使用单片渐变探针时选 `topo_templates.metal_hex.MetalHexStraight`。
- AB 直波导，使用开槽双枝节叉形探针时选 `topo_templates.fork_waveguide.ForkWaveguide`。

**几何预检。** 按[运行环境](../runtime.md)选择带 `geometry` 的 Python，用 `device.geometry()` 检查规格、探针与晶格铜面的正面积搭接及基板支撑。断开或悬空时调整规格并复查。用 `device.preview(output_dir)` 将实际多边形的等比例参数图和规格 JSON 输出到用户工作区的绝对路径。

**建模前审批。** 提交[参数草图](../topological-schematic/SKILL.md)，取得对应规格的批准后，在已核对单位和地参考的干净 mm 工程中调用 `device.build(app)`。准备仿真模板时按[模板验收](../topological-modeling/references/evidence.md#template-and-frequency-acceptance)回读设置。

## 金属石英直波导的馈电和板边

沿 x 传播且带探针时，默认左侧为 P1、右侧为 P2。对渐变和叉形探针均执行以下约定。复现用户指定的历史模型时单独记录差异。

1. 从探针实际外端横边提取 x 坐标及 y 区间。石英的 xmin、xmax 分别取 P1 和 P2 所在平面，x 向外延为 0，y 向沿用设计宽度。空气开放边界的扩展空间另设。检查石英完整支撑金属，左右端面与馈电端无间隙或伸出。
2. 在地平面上为每个馈电端保留一条与上方金属端边平行、等宽、投影重合的真实导体边。若整板地只有长边，可沿端边的两个 y 端点将地分成无缝共边的导体片，保留可拾取的边。按实际端宽取值，叉形探针外端用直颈宽度。单独设置底部电壁无法提供可拾取的地边。
3. 每个端口清除旧拾取，依次拾取地端边和探针外端边，调用 CST 的 `create_discrete_face_port` 创建线性边对边离散面端口，默认 50 Ω。两端都从地指向信号端。坐标只用于定位实际边，禁止用中心点之间的线离散端口代替。
4. 预览同时标注两端板边和端口截面。建模后核对两次边拾取的对象、投影、宽度、参考地、法向、端口编号及阻抗，并查验历史中的 `DiscreteFacePort` 和求解器端口消息。只读到两中心坐标不足以证明边对边连接。任一缺项按证据说明。

**旧版模板兼容。** 单片模板可显式传入 `substrate_margin=0`。如果叉形 `ForkWaveguideSpec` 仍校验 x 余量必须为正，先用它生成探针和晶格，然后在预览与 CST 构建中用探针实际外端面重定石英范围，最终石英 x 余量为零。原 `device.build(app)` 只生成几何，须同步修正石英并补齐参考地和面端口。输出图、规格和工程使用同一组修正后的边界。

复现历史设计、调整叉形探针或判断改参后如何重建时，查[金属六边晶格模块说明](../../docs/METAL_HEX.md)。
