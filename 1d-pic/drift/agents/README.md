# 自由漂移验证

验证[自由漂移](../drift.py)与解析解一致，保持速度、权重及粒子数不变，原地更新位置，并检查演化可组合性及时间可逆性。浮点比较采用合理容差。

在 `1d-pic/` 下运行：

```sh
uv run python -m pytest drift/agents
```
