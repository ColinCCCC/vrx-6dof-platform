# vrx-6dof-platform

VRX 船体/水体仿真 + 南京全控六自由度平台 FBFD32 桥接。

提供可直接复用的 ROS 2 仿真与平台通信层，供不同上层应用接入：

- Gazebo Harmonic / VRX 船体、波浪、浮力；
- Gazebo 位姿 → TF；
- 甲板位姿 → FBFD32 UDP（默认 `192.168.1.88:8080`）；
- 平台状态回传解析与监听。

## 环境要求

- ROS 2 Jazzy
- Gazebo Harmonic（gz-sim 8）
- VRX（`vrx_gz`，可用 `vcs import src < dependencies.repos` 拉取）
- `ros_gz_bridge`

## 构建

```bash
colcon build --symlink-install
source install/setup.bash
export VRX_6DOF_DIR=$PWD
```


## 船体模型边界

`worlds/models/marine_am_boat` 只包含船体、压载和浮筒，**不包含机械臂**。
需要带机械臂的模型时，用 `extra_model_path` 指向外部模型目录，优先级高于内置模型：

```bash
ros2 launch vrx_6dof_platform sim.launch.py \
  extra_model_path:=/path/to/models
```

## 启动

```bash
./scripts/stop_sim.sh   # 启动前清理残留实例，避免多实例抢 TF
ros2 launch vrx_6dof_platform sim.launch.py
```

常用参数：

```bash
# 无界面
ros2 launch vrx_6dof_platform sim.launch.py headless:=true

# 默认实际发送 UDP；只打印时加 dry_run:=true
ros2 launch vrx_6dof_platform sim.launch.py

# 指定平台地址
ros2 launch vrx_6dof_platform sim.launch.py \
  platform_host:=192.168.1.88 platform_port:=8080
```


## 波浪参数

`sim.launch.py` 直接支持：

```bash
ros2 launch vrx_6dof_platform sim.launch.py   wave_gain:=0.8 wave_period:=1.0   wave_steepness:=0.2 wave_direction:=0.0
```

| 参数 | 默认 | 含义 |
| --- | --- | --- |
| `wave_gain` | 0.3 | 波浪幅值/强度 |
| `wave_period` | 2.0 s | 波浪周期，越小越急 |
| `wave_steepness` | 0.0 | 波陡 |
| `wave_direction` | 0.8 | 波浪方向（rad） |

由 `wave_publisher` 节点每秒重发到 `/vrx/wavefield/parameters`，无需再手动 `gz topic`。

### 波浪预设

以下命令默认 `dry_run:=false`，会实际向平台发送 UDP；未接平台时加 `dry_run:=true`。

缓浪（默认）：

```bash
ros2 launch vrx_6dof_platform sim.launch.py \
  wave_gain:=0.3 wave_period:=2.0 \
  wave_steepness:=0.0 wave_direction:=0.8
```

中浪：

```bash
ros2 launch vrx_6dof_platform sim.launch.py \
  wave_gain:=0.6 wave_period:=1.3 \
  wave_steepness:=0.15 wave_direction:=0.8
```

急浪：

```bash
ros2 launch vrx_6dof_platform sim.launch.py \
  wave_gain:=1.0 wave_period:=0.9 \
  wave_steepness:=0.3 wave_direction:=0.8
```

| 预设 | gain | period | steepness | 适用 |
| --- | --- | --- | --- | --- |
| 缓浪 | 0.3 | 2.0 s | 0.0 | 常规验证、平台联动 |
| 中浪 | 0.6 | 1.3 s | 0.15 | 补偿算法中等强度测试 |
| 急浪 | 1.0 | 0.9 s | 0.3 | 高动态、极限工况测试 |

## 接口

| 接口 | 说明 |
| --- | --- |
| TF `vrx_smoke_test` → `marine_am_boat` | 甲板/船体位姿 |
| UDP → `platform_host:platform_port` | FBFD32 32 字节位姿指令 |
| `command_monitor` | 解析平台回传状态 |
| `/world/vrx_smoke_test/...` | Gazebo 标准服务与话题 |

## 节点

| 节点 | 作用 |
| --- | --- |
| `wamv_pose_bridge` | gz 位姿 → TF，默认 100 Hz |
| `deck_pose_bridge` | TF → FBFD32 UDP，默认 20 Hz |
| `command_monitor` | 平台回传状态解析 |
| `gz_trail` / `ee_trail` | 可选轨迹可视化 |

## 配置

- `src/vrx_6dof_platform/config/platform_bridge.yaml`：平台地址、端口、dry-run、参考模式；
- 环境变量 `VRX_6DOF_DIR`：指向本仓库根目录，launch 用它定位 `worlds/` 与 `config/`。

## 目录

```text
worlds/                       VRX 世界、船体、波浪模型
src/vrx/                      VRX 源码
src/vrx_6dof_bridge/          Gazebo 位姿桥（C++）
src/vrx_6dof_platform/        平台桥接、监听、launch
docs/diagrams/                Archify 框图源文件与 PNG
```

## 框图

![平台闭环](docs/diagrams/node-topology.png)

![依赖关系](docs/diagrams/dependencies.png)
