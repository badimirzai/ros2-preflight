# ros2-preflight
Preflight checks for ROS 2 robot configs (URDF/Xacro, ros2_control, params) before you launch.

## Prerequisites
- Ubuntu 22.04
- ROS 2 Humble installed and sourced from `/opt/ros/humble/setup.bash`
- `python3-yaml` installed (apt or pip)

## Clone and build (new workspace)
```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/badimirzai/ros2-preflight
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## Run
```bash
ros2 run ros2_preflight preflight --help
ros2 run ros2_preflight preflight --urdf src/ros2-preflight/examples/bad.urdf
ros2 run ros2_preflight preflight --urdf src/ros2-preflight/examples/good.urdf
```
