#!/usr/bin/env python3
"""Quick graph generation for reactor operation"""

import numpy as np
import matplotlib.pyplot as plt
from reactor_simulator import NuclearReactor
import matplotlib
matplotlib.use('Agg')

# Create and run reactor
print("시뮬레이션 실행 중...")
reactor = NuclearReactor()

# Simple startup
reactor.set_coolant_flow(50)
reactor.withdraw_control_rods(50)
for _ in range(500):
    reactor.step()

reactor.set_coolant_flow(100)
reactor.withdraw_control_rods(25)
for _ in range(500):
    reactor.step()

# Run at power
for _ in range(1000):
    reactor.step()

# Shutdown
reactor.insert_control_rods(100)
reactor.set_coolant_flow(25)
for _ in range(500):
    reactor.step()

print("그래프 생성 중...")

# Create simple plot
fig, axes = plt.subplots(2, 2, figsize=(12, 10))
fig.suptitle('Nuclear Reactor Operation', fontsize=16, fontweight='bold')

h = reactor.history
time_min = np.array(h['time']) / 60  # minutes

# Temperature
axes[0, 0].plot(time_min, h['core_temp'], 'r-', label='Core Temp')
axes[0, 0].plot(time_min, h['coolant_outlet_temp'], 'b-', label='Coolant')
axes[0, 0].set_xlabel('Time (min)')
axes[0, 0].set_ylabel('Temperature (°C)')
axes[0, 0].set_title('Temperature')
axes[0, 0].legend()
axes[0, 0].grid(True, alpha=0.3)

# Pressure
axes[0, 1].plot(time_min, h['primary_pressure'], 'g-')
axes[0, 1].set_xlabel('Time (min)')
axes[0, 1].set_ylabel('Pressure (bar)')
axes[0, 1].set_title('Primary Pressure')
axes[0, 1].grid(True, alpha=0.3)

# Power
axes[1, 0].plot(time_min, h['thermal_power'], 'orange')
axes[1, 0].set_xlabel('Time (min)')
axes[1, 0].set_ylabel('Power (MW)')
axes[1, 0].set_title('Thermal Power')
axes[1, 0].grid(True, alpha=0.3)

# Control Rods
axes[1, 1].plot(time_min, h['control_rod_position'], 'brown')
axes[1, 1].set_xlabel('Time (min)')
axes[1, 1].set_ylabel('Position (% inserted)')
axes[1, 1].set_title('Control Rod Position')
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('quick_reactor_graph.png', dpi=100)
print("✅ 그래프 저장: quick_reactor_graph.png")

# Print statistics
print(f"\n최대 온도: {max(h['core_temp']):.1f}°C")
print(f"최대 압력: {max(h['primary_pressure']):.1f} bar")
print(f"최대 출력: {max(h['thermal_power']):.0f} MW")