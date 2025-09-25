#!/usr/bin/env python3
"""
Generate reactor operation graphs
원자로 운전 그래프 생성
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from reactor_simulator import NuclearReactor
import os

# Set matplotlib backend
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

def run_complete_cycle():
    """Run complete reactor cycle and generate comprehensive graphs"""

    print("\n" + "="*60)
    print("   원자로 운전 시뮬레이션 및 그래프 생성")
    print("="*60)

    # Create reactor
    reactor = NuclearReactor()
    print("\n✅ 원자로 생성 완료")

    # HEAT-UP SEQUENCE
    print("\n🚀 HEAT-UP 시퀀스 시작...")

    # Phase 1: Initial conditions
    print("  Phase 1: 초기 조건 설정")
    reactor.set_coolant_flow(10)
    for _ in range(100):
        reactor.step()

    # Phase 2: First criticality approach
    print("  Phase 2: 임계 접근")
    reactor.set_coolant_flow(25)
    reactor.withdraw_control_rods(30)  # 70% inserted
    for _ in range(200):
        reactor.step()

    # Phase 3: Temperature rise
    print("  Phase 3: 온도 상승")
    reactor.set_coolant_flow(50)
    reactor.withdraw_control_rods(20)  # 50% inserted
    for _ in range(300):
        reactor.step()

    # Phase 4: Power ascension
    print("  Phase 4: 출력 상승")
    reactor.set_coolant_flow(75)
    reactor.withdraw_control_rods(15)  # 35% inserted
    for _ in range(400):
        reactor.step()

    # Phase 5: Full power
    print("  Phase 5: 전출력 도달")
    reactor.set_coolant_flow(100)
    reactor.withdraw_control_rods(10)  # 25% inserted
    for _ in range(500):
        reactor.step()

    status = reactor.get_status()
    print(f"\n  Heat-up 완료:")
    print(f"    출력: {status['thermal_power']:.0f} MW")
    print(f"    온도: {status['core_temp']:.1f}°C")
    print(f"    압력: {status['primary_pressure']:.1f} bar")

    # NORMAL OPERATION
    print("\n⚡ 정상 운전 (1000 스텝)...")
    for i in range(1000):
        reactor.step()
        if i % 250 == 0:
            status = reactor.get_status()
            print(f"    t={status['time']:.0f}s: {status['thermal_power']:.0f} MW")

    # COOL-DOWN SEQUENCE
    print("\n🛑 COOL-DOWN 시퀀스 시작...")

    # Phase 1: Power reduction
    print("  Phase 1: 출력 감발")
    power_steps = [2000, 1500, 1000, 500, 100, 10]
    for target_power in power_steps:
        while reactor.thermal_power > target_power:
            reactor.insert_control_rods(3)
            for _ in range(50):
                reactor.step()
        print(f"    출력 감소: {reactor.thermal_power:.0f} MW")

    # Phase 2: Shutdown
    print("  Phase 2: 원자로 정지")
    reactor.insert_control_rods(100)
    for _ in range(200):
        reactor.step()

    # Phase 3: Cooldown
    print("  Phase 3: 냉각")
    flow_rates = [75, 50, 25, 10, 0]
    for flow in flow_rates:
        reactor.set_coolant_flow(flow)
        for _ in range(200):
            reactor.step()
        status = reactor.get_status()
        print(f"    유량 {flow}%: 온도 {status['core_temp']:.1f}°C")

    final_status = reactor.get_status()
    print(f"\n  Cool-down 완료:")
    print(f"    최종 온도: {final_status['core_temp']:.1f}°C")
    print(f"    최종 압력: {final_status['primary_pressure']:.1f} bar")

    return reactor

def create_comprehensive_plots(reactor):
    """Create comprehensive analysis plots"""

    print("\n📊 그래프 생성 중...")

    history = reactor.history
    time_hours = np.array(history['time']) / 3600  # Convert to hours

    # Create figure with subplots
    fig = plt.figure(figsize=(20, 14))
    gs = gridspec.GridSpec(4, 3, figure=fig, hspace=0.3, wspace=0.25)

    # Main title
    fig.suptitle('PWR Nuclear Reactor Operation - Heat-up & Cool-down Analysis',
                 fontsize=18, fontweight='bold', y=0.98)

    # 1. Temperature evolution
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(time_hours, history['core_temp'], 'r-', linewidth=2, label='Core Temperature')
    ax1.plot(time_hours, history['coolant_outlet_temp'], 'b-', linewidth=2, label='Coolant Outlet')
    ax1.axhline(y=315, color='g', linestyle='--', alpha=0.5, label='Target (315°C)')
    ax1.axhline(y=325, color='r', linestyle='--', alpha=0.5, label='Max Limit (325°C)')
    ax1.fill_between(time_hours, 0, 325, where=np.array(history['core_temp']) > 320,
                      color='red', alpha=0.2, label='Warning Zone')
    ax1.set_xlabel('Time (hours)', fontsize=12)
    ax1.set_ylabel('Temperature (°C)', fontsize=12)
    ax1.set_title('Temperature Profile - Heat-up and Cool-down', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)
    ax1.set_xlim(0, max(time_hours))

    # 2. Pressure evolution
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(time_hours, history['primary_pressure'], 'g-', linewidth=2)
    ax2.axhline(y=155, color='b', linestyle='--', alpha=0.5, label='Normal (155 bar)')
    ax2.axhline(y=160, color='r', linestyle='--', alpha=0.5, label='Max (160 bar)')
    ax2.fill_between(time_hours, 155, 160, color='yellow', alpha=0.2)
    ax2.set_xlabel('Time (hours)', fontsize=11)
    ax2.set_ylabel('Pressure (bar)', fontsize=11)
    ax2.set_title('Primary Pressure', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=9)
    ax2.grid(True, alpha=0.3)

    # 3. Thermal Power
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.plot(time_hours, history['thermal_power'], 'orange', linewidth=2)
    ax3.axhline(y=3000, color='b', linestyle='--', alpha=0.5, label='Rated (3000 MW)')
    ax3.axhline(y=3300, color='r', linestyle='--', alpha=0.5, label='Max (3300 MW)')
    ax3.fill_between(time_hours, 3000, 3300, color='orange', alpha=0.2)
    ax3.set_xlabel('Time (hours)', fontsize=11)
    ax3.set_ylabel('Power (MW)', fontsize=11)
    ax3.set_title('Thermal Power Output', fontsize=12, fontweight='bold')
    ax3.legend(loc='upper right', fontsize=9)
    ax3.grid(True, alpha=0.3)

    # 4. Neutron Flux (log scale)
    ax4 = fig.add_subplot(gs[1, 2])
    neutron_flux_percent = np.array(history['neutron_flux']) * 100
    neutron_flux_percent[neutron_flux_percent <= 0] = 1e-8  # Avoid log(0)
    ax4.semilogy(time_hours, neutron_flux_percent, 'purple', linewidth=2)
    ax4.set_xlabel('Time (hours)', fontsize=11)
    ax4.set_ylabel('Neutron Flux (%)', fontsize=11)
    ax4.set_title('Neutron Flux (Log Scale)', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3, which='both')

    # 5. Control Rod Position
    ax5 = fig.add_subplot(gs[2, 0])
    ax5.plot(time_hours, history['control_rod_position'], 'brown', linewidth=2)
    ax5.fill_between(time_hours, 0, history['control_rod_position'], color='brown', alpha=0.3)
    ax5.set_xlabel('Time (hours)', fontsize=11)
    ax5.set_ylabel('Rod Position (% inserted)', fontsize=11)
    ax5.set_title('Control Rod Position', fontsize=12, fontweight='bold')
    ax5.set_ylim(0, 105)
    ax5.grid(True, alpha=0.3)

    # 6. Reactivity
    ax6 = fig.add_subplot(gs[2, 1])
    ax6.plot(time_hours, history['reactivity'], 'cyan', linewidth=2)
    ax6.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.5)
    ax6.axhline(y=500, color='r', linestyle='--', alpha=0.5, label='Scram Limit')
    ax6.axhline(y=-500, color='b', linestyle='--', alpha=0.5)
    ax6.fill_between(time_hours, -500, 500, color='green', alpha=0.1)
    ax6.set_xlabel('Time (hours)', fontsize=11)
    ax6.set_ylabel('Reactivity (pcm)', fontsize=11)
    ax6.set_title('Total Reactivity', fontsize=12, fontweight='bold')
    ax6.legend(loc='upper right', fontsize=9)
    ax6.grid(True, alpha=0.3)

    # 7. Temperature Rate of Change
    ax7 = fig.add_subplot(gs[2, 2])
    temp_rate = np.gradient(history['core_temp'], history['time']) * 3600  # °C/hour
    ax7.plot(time_hours, temp_rate, 'red', linewidth=1.5, alpha=0.8)
    ax7.axhline(y=55, color='r', linestyle='--', label='Max Heat-up (55°C/hr)')
    ax7.axhline(y=-55, color='b', linestyle='--', label='Max Cool-down (-55°C/hr)')
    ax7.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax7.fill_between(time_hours, -55, 55, color='green', alpha=0.1)
    ax7.set_xlabel('Time (hours)', fontsize=11)
    ax7.set_ylabel('Rate (°C/hour)', fontsize=11)
    ax7.set_title('Temperature Rate of Change', fontsize=12, fontweight='bold')
    ax7.legend(loc='upper right', fontsize=9)
    ax7.grid(True, alpha=0.3)
    ax7.set_ylim(-80, 80)

    # 8. Power-Temperature Correlation
    ax8 = fig.add_subplot(gs[3, 0])
    scatter = ax8.scatter(history['core_temp'], history['thermal_power'],
                         c=time_hours, cmap='viridis', s=2, alpha=0.6)
    ax8.set_xlabel('Core Temperature (°C)', fontsize=11)
    ax8.set_ylabel('Thermal Power (MW)', fontsize=11)
    ax8.set_title('Power-Temperature Relationship', fontsize=12, fontweight='bold')
    ax8.grid(True, alpha=0.3)
    cbar = plt.colorbar(scatter, ax=ax8)
    cbar.set_label('Time (hours)', fontsize=10)

    # 9. Pressure-Temperature Correlation
    ax9 = fig.add_subplot(gs[3, 1])
    scatter2 = ax9.scatter(history['coolant_outlet_temp'], history['primary_pressure'],
                          c=time_hours, cmap='plasma', s=2, alpha=0.6)
    ax9.set_xlabel('Coolant Temperature (°C)', fontsize=11)
    ax9.set_ylabel('Primary Pressure (bar)', fontsize=11)
    ax9.set_title('Pressure-Temperature Relationship', fontsize=12, fontweight='bold')
    ax9.grid(True, alpha=0.3)
    cbar2 = plt.colorbar(scatter2, ax=ax9)
    cbar2.set_label('Time (hours)', fontsize=10)

    # 10. Operation Summary Statistics
    ax10 = fig.add_subplot(gs[3, 2])
    ax10.axis('off')

    # Calculate statistics
    total_time = history['time'][-1] / 3600
    max_temp = max(history['core_temp'])
    max_pressure = max(history['primary_pressure'])
    max_power = max(history['thermal_power'])
    avg_power = np.mean([p for p in history['thermal_power'] if p > 100])

    # Heat-up time (time to reach 90% of max temp)
    target_temp = max_temp * 0.9
    heat_up_time = 0
    for i, temp in enumerate(history['core_temp']):
        if temp >= target_temp:
            heat_up_time = history['time'][i] / 3600
            break

    # Cool-down time (from max power to < 100 MW)
    cool_down_start_idx = np.argmax(history['thermal_power'])
    cool_down_time = 0
    for i in range(cool_down_start_idx, len(history['thermal_power'])):
        if history['thermal_power'][i] < 100:
            cool_down_time = (history['time'][i] - history['time'][cool_down_start_idx]) / 3600
            break

    summary_text = f"""Operation Summary

Total Operation Time: {total_time:.2f} hours

Heat-up Phase:
  • Time to 90% temp: {heat_up_time:.2f} hours
  • Max heat rate: {max(temp_rate):.1f} °C/hr
  • Target achieved: {'Yes' if max_temp > 310 else 'No'}

Steady State:
  • Max Temperature: {max_temp:.1f} °C
  • Max Pressure: {max_pressure:.1f} bar
  • Max Power: {max_power:.0f} MW
  • Avg Power: {avg_power:.0f} MW

Cool-down Phase:
  • Cool-down time: {cool_down_time:.2f} hours
  • Max cool rate: {abs(min(temp_rate)):.1f} °C/hr
  • Final temp: {history['core_temp'][-1]:.1f} °C

Safety Compliance:
  • Heat rate limit: {'✓' if max(temp_rate) <= 55 else '✗'}
  • Cool rate limit: {'✓' if abs(min(temp_rate)) <= 55 else '✗'}
  • Temp limit: {'✓' if max_temp <= 325 else '✗'}
  • Pressure limit: {'✓' if max_pressure <= 160 else '✗'}
"""

    ax10.text(0.1, 0.9, summary_text, transform=ax10.transAxes,
              fontsize=10, verticalalignment='top', fontfamily='monospace',
              bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    ax10.set_title('Operation Statistics', fontsize=12, fontweight='bold')

    # Save figure
    plt.savefig('reactor_operation_complete.png', dpi=150, bbox_inches='tight')
    print("✅ 그래프 저장: reactor_operation_complete.png")

    # Create additional phase-specific plots
    create_phase_plots(history, time_hours)

    return fig

def create_phase_plots(history, time_hours):
    """Create separate plots for each operational phase"""

    # Find phase boundaries
    power = np.array(history['thermal_power'])

    # Heat-up phase: from start to first time reaching >2500 MW
    heat_up_end_idx = np.where(power > 2500)[0][0] if any(power > 2500) else len(power)//3

    # Cool-down phase: from last time >2500 MW to end
    cool_down_start_idx = np.where(power > 2500)[0][-1] if any(power > 2500) else 2*len(power)//3

    # Create Heat-up phase plot
    fig_heat = plt.figure(figsize=(14, 10))
    fig_heat.suptitle('Heat-up Phase Analysis', fontsize=16, fontweight='bold')

    ax1 = plt.subplot(2, 2, 1)
    heat_time = time_hours[:heat_up_end_idx]
    heat_temp = history['core_temp'][:heat_up_end_idx]
    ax1.plot(heat_time, heat_temp, 'r-', linewidth=2)
    ax1.set_xlabel('Time (hours)')
    ax1.set_ylabel('Core Temperature (°C)')
    ax1.set_title('Temperature Rise During Heat-up')
    ax1.grid(True, alpha=0.3)

    ax2 = plt.subplot(2, 2, 2)
    heat_pressure = history['primary_pressure'][:heat_up_end_idx]
    ax2.plot(heat_time, heat_pressure, 'g-', linewidth=2)
    ax2.set_xlabel('Time (hours)')
    ax2.set_ylabel('Pressure (bar)')
    ax2.set_title('Pressure Build-up')
    ax2.grid(True, alpha=0.3)

    ax3 = plt.subplot(2, 2, 3)
    heat_power = history['thermal_power'][:heat_up_end_idx]
    ax3.plot(heat_time, heat_power, 'orange', linewidth=2)
    ax3.set_xlabel('Time (hours)')
    ax3.set_ylabel('Power (MW)')
    ax3.set_title('Power Ascension')
    ax3.grid(True, alpha=0.3)

    ax4 = plt.subplot(2, 2, 4)
    heat_rods = history['control_rod_position'][:heat_up_end_idx]
    ax4.plot(heat_time, heat_rods, 'brown', linewidth=2)
    ax4.set_xlabel('Time (hours)')
    ax4.set_ylabel('Rod Position (% inserted)')
    ax4.set_title('Control Rod Withdrawal')
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('reactor_heatup_phase.png', dpi=150)
    print("✅ 그래프 저장: reactor_heatup_phase.png")

    # Create Cool-down phase plot
    fig_cool = plt.figure(figsize=(14, 10))
    fig_cool.suptitle('Cool-down Phase Analysis', fontsize=16, fontweight='bold')

    ax1 = plt.subplot(2, 2, 1)
    cool_time = time_hours[cool_down_start_idx:] - time_hours[cool_down_start_idx]
    cool_temp = history['core_temp'][cool_down_start_idx:]
    ax1.plot(cool_time, cool_temp, 'b-', linewidth=2)
    ax1.set_xlabel('Time from shutdown start (hours)')
    ax1.set_ylabel('Core Temperature (°C)')
    ax1.set_title('Temperature Decrease During Cool-down')
    ax1.grid(True, alpha=0.3)

    ax2 = plt.subplot(2, 2, 2)
    cool_pressure = history['primary_pressure'][cool_down_start_idx:]
    ax2.plot(cool_time, cool_pressure, 'g-', linewidth=2)
    ax2.set_xlabel('Time from shutdown start (hours)')
    ax2.set_ylabel('Pressure (bar)')
    ax2.set_title('Depressurization')
    ax2.grid(True, alpha=0.3)

    ax3 = plt.subplot(2, 2, 3)
    cool_power = history['thermal_power'][cool_down_start_idx:]
    ax3.semilogy(cool_time, np.maximum(cool_power, 0.1), 'orange', linewidth=2)
    ax3.set_xlabel('Time from shutdown start (hours)')
    ax3.set_ylabel('Power (MW, log scale)')
    ax3.set_title('Power Reduction')
    ax3.grid(True, alpha=0.3, which='both')

    ax4 = plt.subplot(2, 2, 4)
    cool_rods = history['control_rod_position'][cool_down_start_idx:]
    ax4.plot(cool_time, cool_rods, 'brown', linewidth=2)
    ax4.set_xlabel('Time from shutdown start (hours)')
    ax4.set_ylabel('Rod Position (% inserted)')
    ax4.set_title('Control Rod Insertion')
    ax4.grid(True, alpha=0.3)
    ax4.set_ylim(0, 105)

    plt.tight_layout()
    plt.savefig('reactor_cooldown_phase.png', dpi=150)
    print("✅ 그래프 저장: reactor_cooldown_phase.png")

def main():
    """Main function to run simulation and generate all graphs"""

    print("\n" + "⚛️" * 40)
    print("   원자로 운전 시뮬레이션 및 그래프 생성")
    print("   Nuclear Reactor Operation Graph Generation")
    print("⚛️" * 40)

    # Run simulation
    reactor = run_complete_cycle()

    # Generate plots
    create_comprehensive_plots(reactor)

    print("\n" + "="*60)
    print("✅ 모든 그래프 생성 완료!")
    print("\n생성된 파일:")
    print("  1. reactor_operation_complete.png - 전체 운전 분석")
    print("  2. reactor_heatup_phase.png - Heat-up 단계 상세")
    print("  3. reactor_cooldown_phase.png - Cool-down 단계 상세")
    print("="*60)

    # Print final statistics
    history = reactor.history
    print("\n📊 최종 운전 통계:")
    print(f"  • 총 운전 시간: {history['time'][-1]/3600:.2f} 시간")
    print(f"  • 최대 출력: {max(history['thermal_power']):.0f} MW")
    print(f"  • 최고 온도: {max(history['core_temp']):.1f} °C")
    print(f"  • 최고 압력: {max(history['primary_pressure']):.1f} bar")
    print(f"  • SCRAM 발생: {'없음' if not reactor.scram_triggered else '발생'}")

    # Check compliance
    temp_rate = np.gradient(history['core_temp'], history['time']) * 3600
    print(f"\n✅ 규정 준수 확인:")
    print(f"  • Heat-up rate: {max(temp_rate):.1f} °C/hr (한계: 55 °C/hr) - {'준수' if max(temp_rate) <= 55 else '위반'}")
    print(f"  • Cool-down rate: {abs(min(temp_rate)):.1f} °C/hr (한계: 55 °C/hr) - {'준수' if abs(min(temp_rate)) <= 55 else '위반'}")

    print("\n완료!")

if __name__ == "__main__":
    main()