# 1D-PIC 研究

## 已完成：首次完整 1D3V PIC 仿真

从基础算法到完整计算链路：

[最小静电 PIC](minimal-pic/README.md) → [时间推进与能量误差](pic-energy/README.md) → [电磁场中的粒子推进](particle-em/README.md) → [非周期边界与电势](nonperiodic-field/README.md) → [粒子注入与流出](particle-injection/README.md) → [首次完整 1D3V 仿真](target-pic/README.md)。

基准工况、无磁场对照和半时间步长对照已有结果。收尾时使用归档的原始脚本复算基准工况，统计 JSON 与全部 22 个诊断数组逐项完全一致。达到基础计算能力建设的阶段目标，不等同于所有物理解释及数值精度已经完成验证。

## 下一阶段：物理现象与数据分析

- 以已归档结果为起点，理解局部磁场怎样改变电子输运及返回比例。
- 结合相空间、密度、电势和电场，解释局部密度峰值及其形成过程。
- 根据物理疑问决定补充计算，必要时检查网格、宏粒子权重、近壁误差与长期统计稳定性。
- 保持结果、配置与代码版本对应；不预建通用 PIC 框架，不提前建设 GitHub Actions 仿真工作流。

具体工况参数、物理结果及适用边界按实际研究逐步确认。原有各专题的历史笔记保留；本轮复核不代表逐项重跑所有历史试算。

## 公开示例

在仓库根目录运行：

```sh
uv run python 1d-pic/target-pic/target_pic.py 1d-pic/target-pic/example.json output
```

示例参数不是任务书工况。
