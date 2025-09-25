#!/usr/bin/env python3
"""Detailed Heat-up and Cool-down Analysis"""

import numpy as np
import matplotlib.pyplot as plt
from reactor_simulator import NuclearReactor
import matplotlib
matplotlib.use('Agg')

def run_proper_cycle():
    """Run a proper heat-up and cool-down cycle"""
    print("\n🔄 정상 운전 사이클 실행 중...")

    reactor = NuclearReactor()

    # HEAT-UP PHASE
    print("  Heat-up 단계...")

    # Start pumps at low flow
    reactor.set_coolant_flow(10)
    for _ in range(100):
        reactor.step()

    # Gradually increase flow and withdraw rods
    reactor.set_coolant_flow(25)
    reactor.withdraw_control_rods(20)  # 80% inserted
    for _ in range(200):
        reactor.step()

    reactor.set_coolant_flow(50)
    reactor.withdraw_control_rods(20)  # 60% inserted
    for _ in range(300):
        reactor.step()

    reactor.set_coolant_flow(75)
    reactor.withdraw_control_rods(15)  # 45% inserted
    for _ in range(400):
        reactor.step()

    reactor.set_coolant_flow(100)
    reactor.withdraw_control_rods(10)  # 35% inserted
    for _ in range(500):
        reactor.step()

    # Fine tuning to reach target power
    while reactor.thermal_power < 2500:
        reactor.withdraw_control_rods(2)
        for _ in range(100):
            reactor.step()
        if reactor.control_rod_position < 10:
            break

    print(f"    Heat-up 완료: {reactor.thermal_power:.0f} MW, {reactor.core_temp:.1f}°C")

    # STEADY STATE OPERATION
    print("  정상 운전 단계...")
    for _ in range(1500):
        reactor.step()

    # COOL-DOWN PHASE
    print("  Cool-down 단계...")

    # Gradual power reduction
    power_targets = [2000, 1500, 1000, 500, 100, 10]
    for target in power_targets:
        while reactor.thermal_power > target:
            reactor.insert_control_rods(3)
            for _ in range(50):
                reactor.step()

    # Full shutdown
    reactor.insert_control_rods(100)
    for _ in range(200):
        reactor.step()

    # Cooldown with reduced flow
    flow_rates = [75, 50, 25, 10]
    for flow in flow_rates:
        reactor.set_coolant_flow(flow)
        for _ in range(300):
            reactor.step()

    print(f"    Cool-down 완료: {reactor.core_temp:.1f}°C")

    return reactor

# Run simulation
reactor = run_proper_cycle()
h = reactor.history

# Create detailed analysis plots
print("\n📊 상세 분석 그래프 생성 중...")

# Main figure with comprehensive analysis
fig = plt.figure(figsize=(16, 12))
fig.suptitle('PWR Nuclear Reactor: Heat-up and Cool-down Analysis', fontsize=16, fontweight='bold')

# Convert time to hours
time_hours = np.array(h['time']) / 3600

# 1. Temperature with phases marked
ax1 = plt.subplot(3, 3, 1)
ax1.plot(time_hours, h['core_temp'], 'r-', linewidth=2, label='Core')
ax1.plot(time_hours, h['coolant_outlet_temp'], 'b-', linewidth=1.5, label='Coolant')
ax1.axhline(y=315, color='g', linestyle='--', alpha=0.5, label='Target 315°C')
ax1.axhline(y=325, color='r', linestyle='--', alpha=0.5, label='Limit 325°C')

# Mark phases
power = np.array(h['thermal_power'])
heatup_end = np.where(power > 2000)[0][0] if any(power > 2000) else len(power)//3
cooldown_start = np.where(power > 2000)[0][-1] if any(power > 2000) else 2*len(power)//3

ax1.axvspan(0, time_hours[heatup_end], alpha=0.1, color='red', label='Heat-up')
ax1.axvspan(time_hours[heatup_end], time_hours[cooldown_start], alpha=0.1, color='green', label='Steady')
ax1.axvspan(time_hours[cooldown_start], time_hours[-1], alpha=0.1, color='blue', label='Cool-down')

ax1.set_xlabel('Time (hours)')
ax1.set_ylabel('Temperature (°C)')
ax1.set_title('Temperature Profile')
ax1.legend(loc='best', fontsize=8)
ax1.grid(True, alpha=0.3)

# 2. Pressure evolution
ax2 = plt.subplot(3, 3, 2)
ax2.plot(time_hours, h['primary_pressure'], 'g-', linewidth=2)
ax2.axhline(y=155, color='b', linestyle='--', alpha=0.5, label='Normal 155 bar')
ax2.axhline(y=160, color='r', linestyle='--', alpha=0.5, label='Max 160 bar')
ax2.set_xlabel('Time (hours)')
ax2.set_ylabel('Pressure (bar)')
ax2.set_title('Primary Pressure')
ax2.legend(loc='best', fontsize=8)
ax2.grid(True, alpha=0.3)

# 3. Power output
ax3 = plt.subplot(3, 3, 3)
ax3.plot(time_hours, h['thermal_power'], 'orange', linewidth=2)
ax3.axhline(y=3000, color='b', linestyle='--', alpha=0.5, label='Rated 3000 MW')
ax3.set_xlabel('Time (hours)')
ax3.set_ylabel('Power (MW)')
ax3.set_title('Thermal Power')
ax3.legend(loc='best', fontsize=8)
ax3.grid(True, alpha=0.3)

# 4. Temperature rate of change
ax4 = plt.subplot(3, 3, 4)
temp_rate = np.gradient(h['core_temp'], h['time']) * 3600  # °C/hour
ax4.plot(time_hours, temp_rate, 'purple', linewidth=1.5)
ax4.axhline(y=55, color='r', linestyle='--', label='Max heat-up 55°C/hr')
ax4.axhline(y=-55, color='b', linestyle='--', label='Max cool-down -55°C/hr')
ax4.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
ax4.fill_between(time_hours, -55, 55, color='green', alpha=0.1)
ax4.set_xlabel('Time (hours)')
ax4.set_ylabel('Rate (°C/hr)')
ax4.set_title('Temperature Rate of Change')
ax4.legend(loc='best', fontsize=8)
ax4.grid(True, alpha=0.3)
ax4.set_ylim(-70, 70)

# 5. Reactivity
ax5 = plt.subplot(3, 3, 5)
ax5.plot(time_hours, h['reactivity'], 'cyan', linewidth=1.5)
ax5.axhline(y=0, color='black', linestyle='-', linewidth=1)
ax5.axhline(y=500, color='r', linestyle='--', alpha=0.5, label='Scram limit')
ax5.set_xlabel('Time (hours)')
ax5.set_ylabel('Reactivity (pcm)')
ax5.set_title('Total Reactivity')
ax5.legend(loc='best', fontsize=8)
ax5.grid(True, alpha=0.3)

# 6. Control rod position
ax6 = plt.subplot(3, 3, 6)
ax6.plot(time_hours, h['control_rod_position'], 'brown', linewidth=2)
ax6.fill_between(time_hours, 0, h['control_rod_position'], color='brown', alpha=0.3)
ax6.set_xlabel('Time (hours)')
ax6.set_ylabel('Position (% inserted)')
ax6.set_title('Control Rod Position')
ax6.set_ylim(0, 105)
ax6.grid(True, alpha=0.3)

# 7. Power-Temperature correlation
ax7 = plt.subplot(3, 3, 7)
scatter = ax7.scatter(h['core_temp'], h['thermal_power'],
                     c=time_hours, cmap='viridis', s=1, alpha=0.6)
ax7.set_xlabel('Core Temperature (°C)')
ax7.set_ylabel('Thermal Power (MW)')
ax7.set_title('Power-Temperature Relationship')
ax7.grid(True, alpha=0.3)
plt.colorbar(scatter, ax=ax7, label='Time (hr)')

# 8. Pressure-Temperature correlation
ax8 = plt.subplot(3, 3, 8)
scatter2 = ax8.scatter(h['coolant_outlet_temp'], h['primary_pressure'],
                      c=time_hours, cmap='plasma', s=1, alpha=0.6)
ax8.set_xlabel('Coolant Temperature (°C)')
ax8.set_ylabel('Primary Pressure (bar)')
ax8.set_title('P-T Relationship')
ax8.grid(True, alpha=0.3)
plt.colorbar(scatter2, ax=ax8, label='Time (hr)')

# 9. Statistics summary
ax9 = plt.subplot(3, 3, 9)
ax9.axis('off')

# Calculate statistics
total_time = h['time'][-1] / 3600
max_temp = max(h['core_temp'])
max_pressure = max(h['primary_pressure'])
max_power = max(h['thermal_power'])
final_temp = h['core_temp'][-1]

# Heat-up and cool-down times
heatup_time = time_hours[heatup_end]
cooldown_time = time_hours[-1] - time_hours[cooldown_start]

stats_text = f"""Operation Statistics

Total time: {total_time:.2f} hours

Heat-up Phase:
• Duration: {heatup_time:.2f} hours
• Max rate: {max(temp_rate[:heatup_end]):.1f} °C/hr
• Compliance: {'✓' if max(temp_rate[:heatup_end]) <= 55 else '✗'}

Steady State:
• Max temp: {max_temp:.1f} °C
• Max pressure: {max_pressure:.1f} bar
• Max power: {max_power:.0f} MW

Cool-down Phase:
• Duration: {cooldown_time:.2f} hours
• Max rate: {abs(min(temp_rate[cooldown_start:])):.1f} °C/hr
• Final temp: {final_temp:.1f} °C
• Compliance: {'✓' if abs(min(temp_rate[cooldown_start:])) <= 55 else '✗'}

Safety:
• SCRAM events: {'None' if not reactor.scram_triggered else 'Yes'}
• Temp limit OK: {'✓' if max_temp <= 325 else '✗'}
• Pressure limit OK: {'✓' if max_pressure <= 160 else '✗'}
"""

ax9.text(0.1, 0.95, stats_text, transform=ax9.transAxes,
         fontsize=10, verticalalignment='top', fontfamily='monospace',
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

plt.tight_layout()
plt.savefig('detailed_reactor_analysis.png', dpi=120, bbox_inches='tight')
print("✅ 상세 분석 그래프 저장: detailed_reactor_analysis.png")

# Create separate heat-up and cool-down focused plots
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig2.suptitle('Heat-up and Cool-down Phase Details', fontsize=14, fontweight='bold')

# Heat-up phase detail
heatup_hours = time_hours[:heatup_end]
heatup_temp = h['core_temp'][:heatup_end]
heatup_power = h['thermal_power'][:heatup_end]

ax1.plot(heatup_hours, heatup_temp, 'r-', linewidth=2, label='Temperature')
ax1_twin = ax1.twinx()
ax1_twin.plot(heatup_hours, heatup_power, 'orange', linewidth=2, label='Power')

ax1.set_xlabel('Time (hours)')
ax1.set_ylabel('Temperature (°C)', color='r')
ax1_twin.set_ylabel('Power (MW)', color='orange')
ax1.set_title('Heat-up Phase Detail')
ax1.grid(True, alpha=0.3)
ax1.tick_params(axis='y', labelcolor='r')
ax1_twin.tick_params(axis='y', labelcolor='orange')

# Cool-down phase detail
cooldown_hours = time_hours[cooldown_start:] - time_hours[cooldown_start]
cooldown_temp = h['core_temp'][cooldown_start:]
cooldown_power = h['thermal_power'][cooldown_start:]

ax2.plot(cooldown_hours, cooldown_temp, 'b-', linewidth=2, label='Temperature')
ax2_twin = ax2.twinx()
ax2_twin.semilogy(cooldown_hours, np.maximum(cooldown_power, 0.1), 'purple', linewidth=2, label='Power')

ax2.set_xlabel('Time from shutdown (hours)')
ax2.set_ylabel('Temperature (°C)', color='b')
ax2_twin.set_ylabel('Power (MW, log)', color='purple')
ax2.set_title('Cool-down Phase Detail')
ax2.grid(True, alpha=0.3)
ax2.tick_params(axis='y', labelcolor='b')
ax2_twin.tick_params(axis='y', labelcolor='purple')

plt.tight_layout()
plt.savefig('heatup_cooldown_phases.png', dpi=120, bbox_inches='tight')
print("✅ Heat-up/Cool-down 상세 그래프 저장: heatup_cooldown_phases.png")

print("\n✅ 모든 그래프 생성 완료!")
print("\n📊 최종 운전 요약:")
print(f"  • Heat-up: {heatup_time:.1f} 시간 (최대 {max(temp_rate[:heatup_end]):.1f} °C/hr)")
print(f"  • Cool-down: {cooldown_time:.1f} 시간 (최대 {abs(min(temp_rate[cooldown_start:])):.1f} °C/hr)")
print(f"  • 최종 달성: {max_power:.0f} MW, {max_temp:.1f}°C, {max_pressure:.1f} bar")
print(f"  • 안전 규정: {'모두 준수 ✓' if max(temp_rate) <= 55 and abs(min(temp_rate)) <= 55 else '일부 위반 ✗'}")