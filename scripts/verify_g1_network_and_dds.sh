#!/usr/bin/env bash
# verify_g1_network_and_dds.sh
# Read-only pre-flight diagnostic for Unitree G1 EDU wired Ethernet, ROS 2 Humble, and CycloneDDS 0.10.2.
set -u

echo "== 1. Host Identity & OS =="
cat /etc/machine-id 2>/dev/null || echo "machine-id: unavailable"
lsb_release -ds 2>/dev/null || uname -a
head -n 1 /etc/nv_tegra_release 2>/dev/null || echo "nv_tegra_release: non-Jetson workstation"

echo ""
echo "== 2. Network Interfaces & 192.168.123.x Robot Subnet =="
if command -v ip >/dev/null 2>&1; then
  ip -br addr show
  ip -br addr show | grep -q "192\.168\.123\." && echo "OK: 192.168.123.x interface detected" || echo "WARN: no 192.168.123.x interface configured"
else
  echo "ip command not installed"
fi

echo ""
echo "== 3. ROS 2 & CycloneDDS Environment =="
echo "ROS_DISTRO=${ROS_DISTRO:-unset}"
echo "ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-unset}"
echo "RMW_IMPLEMENTATION=${RMW_IMPLEMENTATION:-unset}"
echo "CYCLONEDDS_URI=${CYCLONEDDS_URI:-unset}"
if command -v ros2 >/dev/null 2>&1; then
  ros2 doctor --report 2>/dev/null | grep -iE "rmw|middleware|platform" || true
else
  echo "ros2 CLI not found in PATH"
fi

echo ""
echo "== 4. Python Version Guard (avoid Python 3.13 cyclonedds issue #29) =="
python3 --version 2>/dev/null || echo "python3 not found"
python3 -c "import sys, gc; v=sys.version_info[:2]; print('version_ok_3_10_or_3_11:', v in ((3,10),(3,11)), '| gc_enabled:', gc.isenabled())" 2>/dev/null || true

echo ""
echo "== Reminder =="
echo "Use a load-rated gantry and hardware E-stop before enabling low-level torque."
echo "Unitree Go2 / Go2-W run closed factory WebRTC and are excluded from remote SSH fleet management."
