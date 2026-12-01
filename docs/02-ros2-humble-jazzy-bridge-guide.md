# ROS 2 Humble & Jazzy Bridge Guide for Unitree G1 EDU

**Direct answer:** Unitree's official `unitree_ros2` and `unitree_hg` packages target **Ubuntu 22.04 + ROS 2 Humble + Eclipse CycloneDDS 0.10.2**, which directly supports native Jetson Orin JetPack 6 hosts. If your developer workstation runs **Ubuntu 24.04 + ROS 2 Jazzy**, run a ROS 2 Humble container using `--net=host` and `--ipc=host` ([`docker/docker-compose.ros2-humble-bridge.yml`](../docker/docker-compose.ros2-humble-bridge.yml)) pinned to your robot Ethernet NIC—eliminating ABI drift, empty `ros2 topic echo` outputs, and 100% of container bridge multicast drops.

![Official Unitree G1 EDU running ROS 2 Humble and JetPack 6](https://www.lllrobots.com/assets/unitree_official/g1-edu/card.jpg)

![Official Unitree Dex5-1 five-finger dexterous hand](https://www.lllrobots.com/assets/unitree_official/dex5-1/card.png)

![Official Unitree R1 humanoid platform](https://www.lllrobots.com/assets/unitree_official/r1/card.jpg)

## 1. ROS 2 Humble (Native) vs. ROS 2 Jazzy (Host/Container Bridge)

| Setup Pattern | Recommended OS / Runtime | Key Environment Flags | Common Failure Mode & Verified Fix |
| --- | --- | --- | --- |
| **Native Humble on Orin / x86_64** | Ubuntu 22.04 LTS + ROS 2 Humble + CycloneDDS `0.10.2` | `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`, `CYCLONEDDS_URI`, `ROS_DOMAIN_ID=0` | `ros2 topic list` shows `/lowstate` but `echo` hangs -> pin dedicated Ethernet NIC in XML |
| **Jazzy Laptop -> G1 EDU via Humble Container** | Ubuntu 24.04 host + Humble Docker container (`network_mode: host`, `ipc: host`) | Mount `cyclonedds_g1_direct.xml` into container; disable Docker bridge NAT | Topics vanish inside container (`g1pilot#30`) -> switch from default Docker bridge to `--net=host` |
| **Cross-Distro Relay (Humble <-> Jazzy)** | Dedicated Humble DDS bridge node translating `unitree_hg` to standard ROS 2 messages | Match `BEST_EFFORT` vs. `RELIABLE` QoS explicitly on sensor and state topics | Silent subscriber drop on QoS mismatch -> inspect with `ros2 topic info -v /lowstate` |
| **Onboard Perception Co-Residency** | Jetson Orin (JetPack 6) running perception alongside locomotion | Quantized TensorRT engines; CPU/GPU pinning separated from control loop | Unquantized PyTorch OOM / thermal throttling -> budget <= 530MB VRAM as in **GUMA Robots Studio** |

## 2. Launching the Host-Networked ROS 2 Humble Bring-Up Shell

> **Honest scope:** `docker-compose.ros2-humble-bridge.yml` starts an interactive host-networked ROS 2 Humble bring-up shell with `rmw_cyclonedds_cpp` pre-installed so Ubuntu 24.04 laptops can run Humble tools directly against the robot subnet. It does **not** implement an automated Humble-to-Jazzy topic relay or bundle `unitree_ros2` messages—build/source `unitree_ros2` inside the mounted `/workspace` before echoing custom `unitree_hg` types.

1. **Edit the robot NIC name** in [`configs/cyclonedds_g1_direct.xml`](../configs/cyclonedds_g1_direct.xml) (`enp3s0` by default) to match your wired `192.168.123.x` Ethernet port.

2. **Start the host-networked Humble bring-up container**:

```bash
docker compose -f docker/docker-compose.ros2-humble-bridge.yml run --rm unitree_g1_humble_bridge bash
```

3. **Verify middleware and live topic cadence inside the container**:

```bash
bash scripts/verify_g1_network_and_dds.sh
ros2 topic info -v /lowstate
ros2 topic hz /lowstate --window 50
```

## 3. Onboard Compute Discipline & Hardware Boundaries

- **530MB Orin perception benchmark**: Inside **GUMA Robots Studio** and **GUMA Embodied Brain**, TensorRT-optimized L6 dynamic obstacle classification (YOLOE) stays within **530MB VRAM**, sustaining **10Hz mapless obstacle avoidance** across 8 physical Unitree G1 units without starving locomotion control.

- **Dex5-1 & R1 cross-model sync**: Before connecting Unitree Dex5-1 or R1 over ROS 2, pull the latest `unitree_ros` inertia/model commits and verify `rt/lowcmd` joint mappings—see our companion repo [unitree-dev-onboarding-notes](https://github.com/zbrteamo/unitree-dev-onboarding-notes).

- **Go2 boundary**: Unitree Go2 / Go2-W runs closed factory WebRTC and is excluded from remote SSH fleet automation.

---

**Building a multi-unit ROS 2 stack on Unitree G1 EDU?**
[GUMA Robotics English Hub](https://www.lllrobots.com/en/?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Request ROS 2 / SDK2 Engineering Support](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Full ROS 2 & CycloneDDS Troubleshooting Guide](https://www.lllrobots.com/en/insights/unitree-ros2-cyclonedds-dex5-r1-as2-lowlevel-troubleshooting-guide.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Interactive 3D System Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart)
