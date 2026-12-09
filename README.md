# Electric Propulsion Lab

电推进领域的学习与计算研究。

## 研究原则

- **研究目标。** 兼顾成果可信性与研究者的认知发展，使研究精力集中于真正有价值的问题。
- **主线优先。** 从整体目标判断局部问题的重要性，优先补齐必要能力。先建立整体认识，再按实际需求逐步深化。
- **重视边际收益。** 完善本身也有代价。接受合理的不完善，不为局部完备消耗过多研究资源。
- **实质精简。** 精简的本质是价值取舍，而非形式压缩。区分主次，主动舍弃价值较低的内容，使重要的知识、规则与结构得到充分关注。重视表达的认知价值，使图解、代码与文字相互补充。
- **自然演进。** 核心认真维护，外围允许自然积累。接受合理的重复与混乱，按实际需求整理、抽象和重构。

## 研究组织

- [projects/](projects/)：以小专题为基本研究单位。对话中自然积累研究过程，阶段性独立复述后整理成果；专题之间暂不强求统一结构或公共接口。
- [docs/agents/](docs/agents/)：由研究者在对话结束、归档前手动触发的研究纪要，按时间积累，用于回顾和交接。
- [archive/](archive/)：历史研究体系，按需查阅，不作为现行实现或协作规范。

具体协作方式见 [AGENTS.md](AGENTS.md)。

## 当前研究

已完成首次完整 1D3V PIC 仿真里程碑。从一维周期静电 PIC 出发，逐步补齐时间推进、磁场运动、非周期求场和开放粒子边界，并组合为 SI 单位下的目标工况仿真。

| 专题 | 核心成果 |
| --- | --- |
| [最小 PIC 等离子体振荡](projects/minimal-pic/README.md) | CIC 与自洽静电计算 |
| [时间推进与能量误差](projects/pic-energy/README.md) | 蛙跳时间层、离散误差 |
| [电磁场中的粒子推进](projects/particle-em/README.md) | Boris 推进与 1D3V |
| [非周期边界与电势](projects/nonperiodic-field/README.md) | 固定电势、边界控制体积 |
| [粒子注入与流出](projects/particle-injection/README.md) | 固定权重、通量采样、吸收边界 |
| [首次完整 1D3V 仿真](projects/target-pic/README.md) | 完整计算链路及可复算基线 |

下一阶段重点转向物理现象和数据分析，而非继续扩展通用计算框架。详见[研究路线](docs/roadmap.md)。

运行公开示例（独立演示参数，不是任务书工况）：

```sh
uv run python projects/target-pic/target_pic.py projects/target-pic/example.json output
```

任务书及真实工况配置、原始结果未经公开权限确认不进入公开仓库。
