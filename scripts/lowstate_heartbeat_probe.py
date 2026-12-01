#!/usr/bin/env python3
"""lowstate_heartbeat_probe.py

Read-only Unitree G1 EDU `/lowstate` cadence probe using `unitree_sdk2_python`.
Demonstrates explicit `.Close()` teardown inside `try / finally` to avoid the
Python garbage-collection CycloneDDS segfault documented in unitree_sdk2_python#197.
"""

from __future__ import annotations

import argparse
import time


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Unitree G1 rt/lowstate heartbeat probe.")
    parser.add_argument("--nic", default="enp3s0", help="Ethernet interface facing the Unitree robot")
    parser.add_argument("--domain-id", type=int, default=0, help="CycloneDDS domain ID (default: 0)")
    parser.add_argument("--samples", type=int, default=20, help="Number of rt/lowstate reads")
    parser.add_argument("--timeout", type=float, default=1.0, help="Per-read timeout in seconds")
    args = parser.parse_args()

    from unitree_sdk2py.core.channel import ChannelFactoryInitialize, ChannelSubscriber
    from unitree_sdk2py.idl.unitree_hg.msg.dds_ import LowState_

    ChannelFactoryInitialize(args.domain_id, args.nic)
    sub = ChannelSubscriber("rt/lowstate", LowState_)
    received = 0
    t0 = time.monotonic()
    try:
        sub.Init()
        for _ in range(args.samples):
            msg = sub.Read(timeout=args.timeout)
            if msg is not None:
                received += 1
        elapsed = max(time.monotonic() - t0, 1e-6)
        print(f"nic={args.nic} domain={args.domain_id} received={received}/{args.samples} rate_hz={received/elapsed:.1f}")
        return 0 if received > 0 else 1
    finally:
        # Never rely on implicit Python GC teardown; explicitly release CycloneDDS handles (#197).
        sub.Close()


if __name__ == "__main__":
    raise SystemExit(main())
