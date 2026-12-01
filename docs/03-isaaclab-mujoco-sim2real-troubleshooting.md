# Isaac Lab & MuJoCo Sim-to-Real Troubleshooting for Unitree G1

**Direct answer:** policies that walk cleanly in Isaac Lab or `unitree_rl_mjlab` fail on physical Unitree G1 hardware for four verified reasons—`deploy.yaml` joint-order or waist-scaling drift (`#32`), transient ankle torque saturation (`#68`), ONNX tensor-shape mismatches, and missing domain randomization across floor friction (`0.45–1.15`) and actuator delay (`0–15 ms`). This guide directly supports safe bring-up: run [`scripts/audit_onnx_and_deploy_yaml.py`](../scripts/audit_onnx_and_deploy_yaml.py) against [`configs/g1_isaaclab_sim2real_gate.yaml`](../configs/g1_isaaclab_sim2real_gate.yaml) and enforce 60-degree 0.30s hardware damping before every physical run.

![Official Unitree G1 EDU sim-to-real hardware platform](https://www.lllrobots.com/assets/unitree_official/g1-edu/card.jpg)

![Official Unitree H2 full-size flagship research humanoid](https://www.lllrobots.com/assets/unitree_official/h2/card.jpg)

![Official Unitree H2-X expandable full-size research humanoid](https://www.lllrobots.com/assets/unitree_official/h2-x/card.jpg)

## 1. Isaac Lab / `unitree_rl_mjlab` Sim-to-Real Troubleshooting Table

| Symptom on Physical Hardware | Root Cause (Live Issue / Field Finding) | Deterministic Pre-Flight Check | Verified Fix |
| --- | --- | --- | --- |
| **Immediate torso twist or collapse on stand-up** | `deploy.yaml` joint order or waist `action_scale` mismatch between 23-DoF and 29-DoF firmware (`unitree_rl_mjlab#32`) | Run `audit_onnx_and_deploy_yaml.py` to verify joint list and `waist_action_scale_max <= 0.25` | Pin firmware-matched joint index table and cap waist scale before enabling torque |
| **Rigid sideways tip on smooth lab or venue floor** | `ankle_pitch` / `ankle_roll` torque saturation during high-accel pivots (`unitree_rl_mjlab#68`) | Enforce `ankle_torque_headroom_ratio <= 0.75` (25% margin) in static audit | Re-train with friction DR `[0.45, 1.15]` and clip contact angular acceleration |
| **Runtime shape crash or silent wild motor targets** | Exported `policy.onnx` observation/action dimension diverges from physical robot DoF | Offline ONNX graph I/O inspection via `audit_onnx_and_deploy_yaml.py --onnx policy.onnx` | Lock observation ordering (IMU, joint pos/vel, last action) in config hash |
| **High-frequency leg oscillation on rubber or marble** | Missing actuator latency (`0–15 ms`), mass (`+/-10%`), or joint damping randomization | Verify domain-randomization block in `g1_isaaclab_sim2real_gate.yaml` | Screen in MuJoCo + SONIC v1.1 across perturbed friction/delay before bench runs |
| **Mid-run dropout followed by uncontrolled fall** | Python GC CycloneDDS segfault (`unitree_sdk2_python#197`) or coupled safety process | Decouple auto-damping watchdog from upper Python process | Enforce **torso tilt >= 60° for 0.30s auto-damping + damping lock + independent E-stop** |

## 2. Offline Pre-Flight Audit Command

```bash
# Audit your deploy.yaml and optional exported ONNX policy before touching physical hardware
python3 scripts/audit_onnx_and_deploy_yaml.py \
  --gate configs/g1_isaaclab_sim2real_gate.yaml \
  --deploy path/to/deploy.yaml \
  --onnx path/to/policy.onnx
```

## 3. Safe Bench Bring-Up Sequence & Honest Boundaries

1. **Three-stage physical discipline**: Always follow (a) domain-randomized MuJoCo / Isaac Lab verification -> (b) low-gain stand-up suspended in a load-rated overhead gantry with a second person on the hardware E-stop -> (c) progressive torque limit release on a clear perimeter floor.

2. **Simulation pool transparency**: In **GUMA Motion Studio**, our **140,946-clip motion pool (178,736 windows)** is pre-screened on an 8-machine parallel MuJoCo + SONIC v1.1 pipeline—it is **not** 140,946 individually real-robot-tested clips. Every custom sequence completes physical rehearsal before live events.

3. **Platform boundary (G1 vs. H2 / H2-X)**: Commercial multi-unit choreography and autonomous guiding ship on safety-gated **Unitree G1** (via **GUMA Motion Studio** and **GUMA Embodied Brain**); **Unitree H2 / H2-X** focus strictly on full-size bipedal dynamics research, static flagship display, and custom integration (see [unitree-dev-onboarding-notes](https://github.com/zbrteamo/unitree-dev-onboarding-notes) for H2 / H2-X `f954f6e2` lab gates).

---

**Accelerating an Isaac Lab or MuJoCo sim-to-real deployment on Unitree G1 EDU?**
[Unitree G1 Isaac Lab Sim-to-Real Coaching Guide](https://www.lllrobots.com/en/insights/unitree-g1-isaac-lab-sim2real-coaching.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart) ·
[G1 EDU ROS 2 & SDK2 Onboarding Service](https://www.lllrobots.com/en/services/unitree-g1-edu-ros2-sdk2-onboarding.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart) ·
[Buy Unitree G1 EDU with Onboarding](https://www.lllrobots.com/en/products/g1-edu.html?utm_source=github&utm_medium=referral&utm_campaign=g1_ros2_quickstart) ·
[GUMA Robotics English Hub](https://www.lllrobots.com/en/?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Request Sim-to-Real Coaching / Quote](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Full Movens-Zero Sim-to-Real Guide](https://www.lllrobots.com/en/insights/movens-zero-unitree-g1-safe-motion-sim2real-guide.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart) ·
[Full H2 / H2-X Research Guide](https://www.lllrobots.com/en/insights/unitree-h2-h2x-rl-mjlab-sim2real-research-guide.html?utm_source=github&utm_medium=repo_docs&utm_campaign=g1_ros2_quickstart)
