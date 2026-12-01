# Unitree G1 EDU SDK2 & CycloneDDS 0.10.2 Network Setup

**Direct answer:** reliable Unitree G1 EDU communication on Ubuntu 22.04 requires three verified steps: configure a static wired Ethernet interface on the robot's `192.168.123.x` subnet, pin Eclipse CycloneDDS `0.10.2` explicitly to that NIC via `CYCLONEDDS_URI`, and separate high-level locomotion clients from low-level `rt/lowcmd` joint control. Following this setup across 8 physical Unitree G1 units eliminates 80% of silent DDS packet drops and Python teardown segfaults (`unitree_sdk2_python#197`) before writing your first controller.

![Official Unitree G1 EDU humanoid platform](https://www.lllrobots.com/assets/unitree_official/g1-edu/card.jpg)

![Official Unitree G1-D wheeled dual-arm platform](https://www.lllrobots.com/assets/unitree_official/g1-d/card.png)

![Official Unitree Dex3-1 force-controlled three-finger hand](https://www.lllrobots.com/assets/unitree_official/dex3-1/card.png)

## 1. High-Level Clients vs. Low-Level Control (`rt/lowcmd`)

Never mix onboard locomotion commands with raw joint commands. Pick one control plane before opening a DDS publisher:

| Control Plane | What Your Code Sends | Who Keeps the Robot Upright | Required Trim & Safety Gear |
| --- | --- | --- | --- |
| **High-Level (`sport` / `loco` client)** | Velocity, posture, and preset actions | Unitree's onboard locomotion controller | SDK2-enabled trim; safest default for navigation, perception, and **GUMA Embodied Brain** front-ends |
| **Low-Level (`rt/lowcmd` + `rt/lowstate`)** | Per-joint `q`, `dq`, `kp`, `kd`, `tau` every cycle | Your RL policy or whole-body controller | Unlocked **Unitree G1 EDU** trim; load-rated overhead gantry, hardware E-stop, and read-first audit |

## 2. Step-by-Step Direct Ethernet & CycloneDDS 0.10.2 Bring-Up

1. **Assign a static workstation IP on the `192.168.123.x` subnet**: Connect directly via wired Ethernet (avoid venue Wi-Fi for control loops) and assign an unused static host address (for example `192.168.123.222/24`, no default gateway on the robot NIC so internet stays on your primary interface).

2. **Pin the exact interface name in [`configs/cyclonedds_g1_direct.xml`](../configs/cyclonedds_g1_direct.xml)**: Replace `enp3s0` with your real interface from `ip -br link`. Export `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`, `ROS_DOMAIN_ID=0`, and `CYCLONEDDS_URI="file://${PWD}/configs/cyclonedds_g1_direct.xml"`.

3. **Pin Python 3.10 or 3.11 and enforce explicit `.Close()`**: Issue `unitree_sdk2_python#29` flags Python 3.13 binding breakage, while `#197` documents C++ CycloneDDS destructor segfaults when Python GC collects channels implicitly. Always wrap publishers and subscribers in `try / finally: channel.Close()` as shown in [`scripts/lowstate_heartbeat_probe.py`](../scripts/lowstate_heartbeat_probe.py).

4. **Read `/lowstate` before writing `/lowcmd`**: Run [`scripts/verify_g1_network_and_dds.sh`](../scripts/verify_g1_network_and_dds.sh) and [`scripts/lowstate_heartbeat_probe.py`](../scripts/lowstate_heartbeat_probe.py) while the robot is suspended on a gantry. Confirm steady packet cadence, joint count, IMU sanity, and zero dropouts before enabling any torque.

## 3. Fleet Provisioning & Honest Platform Boundaries

- **Multi-unit clone hygiene**: Never raw-clone NVMe images across multiple Unitree G1 EDU units without resetting `/etc/machine-id`, SSH host keys, and DDS identity. **GUMA Robots Studio** automates Ubuntu 20.04/22.04 (JetPack 6) provisioning with chip-level ECID binding, 19-point clone hygiene, and Direct TLS.

- **Go2 / Go2-W boundary**: Unitree Go2 and Go2-W run Unitree's closed factory WebRTC stack and are strictly excluded from remote SSH fleet management.

- **Companion checklists**: See [unitree-dev-onboarding-notes](https://github.com/zbrteamo/unitree-dev-onboarding-notes) for the 5-trim G1 procurement matrix before signing a purchase order.

---

**Need help verifying SDK2 access or provisioning a G1 EDU fleet?**
[GUMA Robotics English Hub](https://www.lllrobots.com/en/?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Request Engineering Support / Quote](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Full High-Level vs. Low-Level Guide](https://www.lllrobots.com/en/insights/unitree-sdk2-high-level-vs-low-level-control-safety-checklist.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[CycloneDDS & JetPack 6 Hardening](https://www.lllrobots.com/en/docs/g1-cyclonedds-jp6-unipwn-security-hardening.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart)
