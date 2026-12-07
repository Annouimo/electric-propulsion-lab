# 一维静电场计算

均匀截面积的一维静电模型中，高斯定律和静电势的关系为

$$
\frac{\mathrm dE_x}{\mathrm dx}=\frac{\rho}{\varepsilon_0},
\qquad E_x=-\frac{\mathrm d\varphi}{\mathrm dx},
$$

从而有泊松方程

$$
\frac{\mathrm d^2\varphi}{\mathrm dx^2}=-\frac{\rho}{\varepsilon_0}.
$$

这里 \(\rho\) 是总电荷密度，须包括模型中所有相关电荷来源。静电自洽场由电荷分布及场边界条件确定；给定边界电势的贡献已参与求解，不应重复叠加。

## 候选离散关系

若电势和密度位于均匀网格的节点，内部节点的中心差分可写为

$$
\frac{\varphi_{i-1}-2\varphi_i+\varphi_{i+1}}{\Delta x^2}
=-\frac{\rho_i}{\varepsilon_0}.
$$

若电场位于单元中心，相应离散梯度为

$$
E_{i+1/2}=-\frac{\varphi_{i+1}-\varphi_i}{\Delta x}.
$$

这是此前讨论过的候选交错离散形式，完整推导、端点处理与验证尚未完成。需研究离散梯度、散度与泊松方程的一致性，以及 Dirichlet、Neumann、周期边界的适用条件；纯 Neumann 问题还需满足相容条件并选取电势基准。

比较分段线性电势对应的分段常值电场与中心电场线性插值。电场重建、沉积、场采样需联合考察精度、边界行为和守恒性质。求解器与预计算方式待研究，不预定程序接口。
