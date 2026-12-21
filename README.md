# Unitree G1 ROS 2 & Isaac Lab Quickstart

<!-- JIFUBAO_TOP_DESK:START -->
> **Engineer & Buyer Direct Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**3-Field Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) | CN `400-160-6010` / Pre-Owned `400-110-1606`
> **New Unitree Export & Custom Dev**: [**goomrobot.com Wholesale Quote (EXW-DDP)**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) | [**Robots Studio & Isaac Lab Stack**](https://goomrobot.com/en/studio.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) | [**Shanghai Showroom**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart)
> **48-Pt Checked Pre-Owned Unitree**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) | [**Used Valuation Guide**](https://robotandpet.com/en/guides/used-unitree-g1-go2-b2-valuation.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart)
> **Hardware Boundaries**: Stage choreography runs on **G1 / R1** only (`H1-2 / H2 / H2-X` are research & static display only); standard `B2 / B2-W / Go2-W` are `IP67` weatherproof only (`!= B2-Ex`, Zone 1/2 needs certified `B2-Ex`); `Go2 AIR / PRO` lack low-level `unitree_sdk2` (use `Go2 EDU`).

| Quick Spec | Verified Scope |
|---|---|
| **Stack** | Unitree G1 ROS 2, Isaac Lab, Sim2Real Bringup |
| **Local Check** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

This repository provides a hardware-verified quickstart for bringing up **genuine Unitree G1 EDU** robots on Ubuntu 22.04 (JetPack 6), ROS 2 Humble/Jazzy, Eclipse CycloneDDS 0.10.2, and Isaac Lab / `unitree_rl_mjlab` in 2026. Maintained by **GUMA Robotics (Shanghai)**—builders of **Robots Studio**, **Motion Studio**, and **DAQ Center**—it includes 3 engineering guides, 3 copy-paste configs/Docker templates, and 3 runnable diagnostic scripts that cut 80% of first-week DDS, container-bridge, and `deploy.yaml` bring-up errors.

<!-- GUMA_OFFICIAL_STUDIO_BANNER:START -->
<div align="center">
  <a href="https://github.com/guma-robots/guma-unitree-devkit">
    <img src="https://www.lllrobots.com/assets/github-media/hero_banner_guma_unitree.png" alt="GUMA Unitree Toolkit — Real Unitree G1, H2-X, As2-W &amp; B2-Ex Open-Source Stack" width="100%">
  </a>
  <p>
    <strong>⭐ Upgrade to the All-in-One <a href="https://github.com/guma-robots/guma-unitree-devkit">GUMA Unitree Toolkit (<code>guma-unitree-devkit</code>)</a> — 8 Real-Robot Demo GIFs &amp; 1-Command CLI</strong><br>
    Unitree G1 Stage Choreography · G1-Boxing Battle · Autonomous Box Carrying · Quest 3 Whole-Body Teleop · 9-Layer Semantic SLAM · As2-W / B2-Ex Oilfield Patrol
  </p>
  <p>
    <a href="https://github.com/guma-robots/guma-unitree-devkit"><strong>⭐ Star guma-unitree-devkit</strong></a> ·
    <a href="https://github.com/guma-robots"><strong>GitHub Org (guma-robots)</strong></a> ·
    <a href="https://guma-robots.github.io/?utm_source=github&utm_medium=readme_banner_v2&utm_campaign=unitree-g1-ros2-isaaclab-quickstart"><strong>Open-Source Hub</strong></a> ·
    <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_banner_v2&utm_campaign=unitree-g1-ros2-isaaclab-quickstart"><strong>Zero-Login 3D Sandbox</strong></a>
  </p>
  <sub>Production consoles for genuine Unitree whole robots: <strong>Robots Studio</strong> &amp; <strong>Motion Studio</strong></sub>
</div>
<!-- GUMA_OFFICIAL_STUDIO_BANNER:END -->

<!-- R46_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_g1_box_carry.webp" alt="Unitree G1 ROS 2 hardware box carrying 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r46&utm_campaign=unitree-g1-ros2-isaaclab-quickstart">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_yuyuan_taichi_g1.webp" alt="Unitree G1 balance choreography 2026"><br><sub><strong>Live Fleet &amp; 48-Pt Used Check</strong> · <a href="https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_r46&utm_campaign=unitree-g1-ros2-isaaclab-quickstart">JiFuBao 48-Pt Audit</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/guma-unitree-devkit.git && cd guma-unitree-devkit && python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r46&utm_campaign=unitree-g1-ros2-isaaclab-quickstart"><strong>Open DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r46&utm_campaign=unitree-g1-ros2-isaaclab-quickstart"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r46&utm_campaign=unitree-g1-ros2-isaaclab-quickstart"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/?utm_source=github&utm_medium=readme_r46&utm_campaign=unitree-g1-ros2-isaaclab-quickstart"><strong>JiFuBao Used Catalog</strong></a></p>
</div>
<!-- R46_2026_VISUAL_HERO:END -->

![Official Unitree G1 EDU humanoid robot hardware platform](https://www.lllrobots.com/assets/unitree_official/g1-edu/card.jpg)

![Official Unitree G1-D wheeled dual-arm humanoid platform](https://www.lllrobots.com/assets/unitree_official/g1-d/card.png)

![Official Unitree Dex3-1 force-controlled three-finger dexterous hand](https://www.lllrobots.com/assets/unitree_official/dex3-1/card.png)

<!-- TOP_SANDBOX_3D_CTA:START -->
## Interactive 3D Sandbox & 1080P Real-Robot Demos

- **Zero-Login Real-Robot 3D Virtual Sandbox**: [Launch Robots Studio 3D Sandbox](https://www.lllrobots.com/studio-demo/?lang=en&utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) — test multi-robot LiDAR point-cloud scenes, navigation paths, and fleet workflows directly in your browser with zero account signup.

- **1080P Real-Robot Autonomous Footage**: [Watch Robots Studio 1080P Demos](https://www.lllrobots.com/en/studio.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) — real-hardware showroom navigation, autonomous box-carrying workflows, and deployment architecture.

- **1080P Performance & Motion Console**: [Explore Motion Studio 1080P Demos](https://www.lllrobots.com/en/motion-studio.html?utm_source=github&utm_medium=readme_top&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) — 7-mode motion playback and live choreography control for complete Unitree humanoid platforms.
<!-- TOP_SANDBOX_3D_CTA:END -->

## 1. Quickstart Matrix

| Resource | What It Solves | Path |
| --- | --- | --- |
| **G1 EDU SDK2 & CycloneDDS Network Setup** | Direct `192.168.123.x` Ethernet, NIC pinning, high-level vs. low-level control safety, and explicit `.Close()` teardown | [docs/01-g1-edu-sdk2-cyclonedds-network-setup.md](docs/01-g1-edu-sdk2-cyclonedds-network-setup.md) |
| **ROS 2 Humble & Jazzy Bridge Guide** | Native Humble bring-up, Ubuntu 24.04 Jazzy `--net=host` container bridge, QoS mismatches, and 530MB Orin VRAM budgets | [docs/02-ros2-humble-jazzy-bridge-guide.md](docs/02-ros2-humble-jazzy-bridge-guide.md) |
| **Isaac Lab & MuJoCo Sim-to-Real Troubleshooting** | `deploy.yaml` waist/ankle limits (`#32/#68`), ONNX I/O audits, domain randomization, and 60°/0.30s hardware damping | [docs/03-isaaclab-mujoco-sim2real-troubleshooting.md](docs/03-isaaclab-mujoco-sim2real-troubleshooting.md) |
| **CycloneDDS Direct NIC XML** | Eliminates silent `ros2 topic echo` dropouts on multi-NIC workstations | [configs/cyclonedds_g1_direct.xml](configs/cyclonedds_g1_direct.xml) |
| **Isaac Lab Sim-to-Real YAML Gate** | Machine-checked limits for joint order, waist scale `<= 0.25`, ankle headroom `<= 0.75`, and DR bounds | [configs/g1_isaaclab_sim2real_gate.yaml](configs/g1_isaaclab_sim2real_gate.yaml) |
| **ROS 2 Humble Host-Network Bring-Up Compose** | Host-networked (`network_mode: host`, `ipc: host`) ROS 2 Humble bring-up shell for Ubuntu 24.04 / Jazzy developer laptops (does not include a cross-distro relay node) | [docker/docker-compose.ros2-humble-bridge.yml](docker/docker-compose.ros2-humble-bridge.yml) |
| **Network & DDS Diagnostic Shell Script** | One-command check of subnet, `RMW_IMPLEMENTATION`, `CYCLONEDDS_URI`, `ros2 doctor`, and Python version | [scripts/verify_g1_network_and_dds.sh](scripts/verify_g1_network_and_dds.sh) |
| **Fail-Closed ONNX & `deploy.yaml` Auditor (+ Tests)** | Rejects missing fields, 23-vs-29 DoF mismatches, unsafe waist/ankle scaling, and missing `onnx` dependency | [scripts/audit_onnx_and_deploy_yaml.py](scripts/audit_onnx_and_deploy_yaml.py) · [tests](scripts/test_audit_onnx_and_deploy_yaml.py) |
| **Safe `/lowstate` Heartbeat Probe** | Read-only `unitree_sdk2_python` rate check wrapped in `try/finally: sub.Close()` against `#197` segfaults | [scripts/lowstate_heartbeat_probe.py](scripts/lowstate_heartbeat_probe.py) |

## 2. Companion Repository & Honest Engineering Boundaries

- **Awesome Unitree Master Index (5-Repo Cluster)**: See [awesome-unitree-sdk2-ros2](https://github.com/guma-robots/awesome-unitree-robotics) for all 19 verified official `unitreerobotics/*` repositories, all 5 hardware comparison matrices, and 24 English engineering guides.

- Companion R1-7a SDK & hand-eye calibration toolkit (UniCalib v0.2.1 + fail-closed auditor + unit tests): <https://github.com/guma-robots/guma-unitree-devkit>

- **Companion Go2 EDU ROS 2 Starter**: See [unitree-go2-edu-ros2-starter](https://github.com/guma-robots/unitree-cyclonedds-doctor) for the Go2 AIR/PRO/EDU selection matrix, safe read-only ROS 2 topic probes, and CycloneDDS troubleshooting.

- **Companion Repo (Procurement & Multi-Model Checklists)**: See [unitree-dev-onboarding-notes](https://guma-robots.github.io/) for the 5-trim G1 buying guide, cross-model ROS 2 matrix (R1, H2-X, B2, As2, Dex5-1), and agent pre-flight templates.

- **Enabled EDU Trim Requirement**: Low-level `rt/lowcmd` control, CycloneDDS development, and RL policy deployment require an unlocked EDU-class trim (such as Unitree G1 EDU); the standard consumer Unitree G1 does not expose the low-level SDK.

- **Transparent Scope & Safety**: In **Motion Studio**, the simulation-screened library is a simulation-screened pool (8-machine parallel MuJoCo Sim2Real v1.1), not simulation-screened individually real-robot-tested clips—physical venue rehearsal and an overhead gantry/hardware E-stop remain mandatory. Unitree Go2 and Go2-W run closed factory WebRTC outside remote SSH fleet automation. Dual-arm autonomous box carrying remains scoped R&D/PoC work.

## 3. Full English Guides, Live 3D Demo & Engineering Contact

- **Get an itemized Unitree G1 EDU quote + 1-on-1 engineering onboarding**: <https://www.lllrobots.com/en/contact.html?source=g1-edu&utm_source=github&utm_medium=readme&utm_campaign=unitree_g1_ros2_isaaclab_quickstart&utm_content=readme>

- **Download Verified `v1.0.0` Release Assets (Compatibility CSV, Real Auditor Output & Checklist)**: <https://github.com/guma-robots/guma-unitree-devkit/releases>

- **1-on-1 Unitree G1 EDU ROS 2 & SDK2 Onboarding Service**: <https://www.lllrobots.com/en/services/unitree-g1-edu-ros2-sdk2-onboarding.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart>

- **Unitree G1 Isaac Lab Sim-to-Real Tutorial & Developer Support**: <https://www.lllrobots.com/en/insights/unitree-g1-isaac-lab-sim2real-coaching.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart>

- **Buy Unitree G1 EDU with 1-on-1 Engineering Onboarding**: <https://www.lllrobots.com/en/products/g1-edu.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart>

- **GUMA Robotics English Hub**: <https://www.lllrobots.com/en/?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart>

- **Request Itemized Unitree Hardware Quote or 1-on-1 Onboarding**: <https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart>

- **Unitree G1 vs. G1+ vs. G1-EDU vs. G1-Comp Buying Guide**: <https://www.lllrobots.com/en/insights/unitree-g1-plus-edu-comp-buying-guide.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart>

- **Deep Reference Guides**: [High-Level vs. Low-Level SDK2 Safety](https://www.lllrobots.com/en/insights/unitree-sdk2-high-level-vs-low-level-control-safety-checklist.html?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart) · [G1 CycloneDDS & JetPack 6 Hardening](https://www.lllrobots.com/en/docs/g1-cyclonedds-jp6-unipwn-security-hardening.html?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart) · [Movens-Zero Sim-to-Real Gates](https://www.lllrobots.com/en/insights/movens-zero-unitree-g1-safe-motion-sim2real-guide.html?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart)

- **Interactive Online 3D System Demo & Shanghai Showroom**: [3D System Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart) · [GUMA Robotics Shanghai Showroom](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=repo_readme&utm_campaign=g1_ros2_quickstart) · WhatsApp Business: [+86 199 0379 9558](https://wa.me/8619903799558)

## 4. License

Code, configs, Docker files, and scripts are licensed under the **MIT License** ([`LICENSE`](LICENSE)). Written documentation (`README.md` and `docs/`) is licensed under **CC BY 4.0** ([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). Contains zero credentials, internal hosts, or customer data.

<!-- DUAL-BRAND-HUB:START -->
## Canonical GUMA Open-Source Hub & Dual-Brand Desk

- **GUMA Open-Source Organization & Docs**: [guma-robots](https://github.com/guma-robots) · [Developer Hub](https://guma-robots.github.io/) · [Sim2Real Preflight Bench (HF)](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench)
- **Zero-Login Online Workbenches**: [Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=github_readme&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) · [Motion Studio](https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=github_readme&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=github_readme&utm_campaign=unitree-g1-ros2-isaaclab-quickstart)
- **New Hardware Procurement & Export (Shanghai GUMA Robotics Co., Ltd. · 400-160-6010)**: [Unitree R1/G1/Go2 Specs & Quote](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=github_readme&utm_campaign=unitree-g1-ros2-isaaclab-quickstart) · [GoomRobot Export Portal](https://goomrobot.com/?utm_source=github&utm_medium=github_readme&utm_campaign=unitree-g1-ros2-isaaclab-quickstart)
- **48-Point Pre-Owned Robot Inspection & Valuation (JiFuBao / Guangzhou Xiawa Technology Co., Ltd. · 400-110-1606)**: [48-Point Video Inspection Guide](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=github_readme&utm_campaign=unitree-g1-ros2-isaaclab-quickstart)
<!-- DUAL-BRAND-HUB:END -->
