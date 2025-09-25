#!/usr/bin/env python3
"""
Nuclear Reactor Simulator Demo Script
Educational demonstration of reactor control with CrewAI
"""

import os
from reactor_simulator import NuclearReactor


def main():
    print("\n" + "⚛️" * 30)
    print("   NUCLEAR REACTOR EDUCATIONAL SIMULATOR")
    print("   PWR Heat-up & Cool-down Operations")
    print("⚛️" * 30)

    print("""
    이 시뮬레이터는 가압경수로(PWR)의 온도와 압력을
    미세하게 조정하는 교육용 프로그램입니다.

    주요 기능:
    1. 원자로 물리 모델 (중성자속, 반응도, 열출력)
    2. 열수력학 시스템 (온도, 압력, 냉각재 유량)
    3. 제어 시스템 (제어봉, 붕소 농도)
    4. 안전 시스템 (SCRAM, 보호 동작)
    """)

    # Create reactor
    reactor = NuclearReactor()
    print("\n✅ 원자로 시뮬레이터 생성 완료")

    print("\n" + "="*60)
    print("   원자로 HEAT-UP 운전 시연")
    print("="*60)

    print("""
    Heat-up 절차:
    1. 냉각재 펌프 시작 (저속)
    2. 제어봉 점진적 인출
    3. 온도 상승률 모니터링 (최대 55°C/시간)
    4. 압력 자연 상승 확인
    5. 임계 도달 및 안정화
    """)

    # Manual controlled startup
    print("\n🚀 Heat-up 시작...")

    # Step 1: Start coolant pumps
    print("\nStep 1: 냉각재 펌프 시작")
    reactor.set_coolant_flow(25)
    for _ in range(50):
        reactor.step()
    status = reactor.get_status()
    print(f"  온도: {status['core_temp']:.1f}°C, 압력: {status['primary_pressure']:.1f} bar")

    # Step 2: Initial rod withdrawal
    print("\nStep 2: 제어봉 초기 인출 (100% → 85%)")
    reactor.withdraw_control_rods(15)
    for _ in range(100):
        reactor.step()
    status = reactor.get_status()
    print(f"  온도: {status['core_temp']:.1f}°C, 반응도: {status['reactivity']:.1f} pcm")

    # Step 3: Increase flow and continue withdrawal
    print("\nStep 3: 유량 증가 및 추가 인출")
    reactor.set_coolant_flow(50)
    reactor.withdraw_control_rods(25)  # Now at 60%
    for _ in range(200):
        reactor.step()
    status = reactor.get_status()
    print(f"  온도: {status['core_temp']:.1f}°C, 출력: {status['thermal_power']:.1f} MW")

    # Step 4: Approach criticality
    print("\nStep 4: 임계 접근")
    reactor.set_coolant_flow(75)
    reactor.withdraw_control_rods(20)  # Now at 40%
    for _ in range(300):
        reactor.step()
    status = reactor.get_status()
    print(f"  상태: {status['state']}, 출력: {status['thermal_power']:.1f} MW")
    print(f"  온도: {status['core_temp']:.1f}°C, 압력: {status['primary_pressure']:.1f} bar")

    # Step 5: Power ascension
    print("\nStep 5: 출력 상승")
    reactor.set_coolant_flow(100)
    target_powers = [100, 500, 1000, 1500]

    for target in target_powers:
        print(f"\n  목표 출력: {target} MW")
        attempts = 0
        while status['thermal_power'] < target * 0.95 and attempts < 10:
            reactor.withdraw_control_rods(3)
            for _ in range(100):
                reactor.step()
            status = reactor.get_status()
            print(f"    현재: {status['thermal_power']:.0f} MW, 온도: {status['core_temp']:.1f}°C")
            attempts += 1

    print("\n" + "="*60)
    print("   원자로 COOL-DOWN 운전 시연")
    print("="*60)

    print("""
    Cool-down 절차:
    1. 출력 단계적 감발
    2. 제어봉 점진적 삽입
    3. 온도 하강률 모니터링 (최대 55°C/시간)
    4. 압력 자연 하강 확인
    5. 냉간 정지 도달
    """)

    print("\n🛑 Cool-down 시작...")

    # Shutdown sequence
    shutdown_powers = [1000, 500, 100, 10]

    for target in shutdown_powers:
        print(f"\n  목표 출력: {target} MW로 감발")
        while status['thermal_power'] > target:
            reactor.insert_control_rods(5)
            for _ in range(50):
                reactor.step()
            status = reactor.get_status()
        print(f"    현재: {status['thermal_power']:.0f} MW, 온도: {status['core_temp']:.1f}°C")

    # Full shutdown
    print("\n  제어봉 완전 삽입")
    reactor.insert_control_rods(100)
    for _ in range(200):
        reactor.step()

    # Cooldown
    print("\n  냉각 과정")
    cooldown_flows = [50, 25, 10]
    for flow in cooldown_flows:
        reactor.set_coolant_flow(flow)
        print(f"    유량: {flow}%")
        for _ in range(200):
            reactor.step()
        status = reactor.get_status()
        print(f"    온도: {status['core_temp']:.1f}°C, 압력: {status['primary_pressure']:.1f} bar")

    print("\n" + "="*60)
    print("   운전 완료 보고서")
    print("="*60)

    final_status = reactor.get_status()
    print(f"""
    최종 상태:
    - 원자로 상태: {final_status['state']}
    - 노심 온도: {final_status['core_temp']:.1f}°C
    - 1차 압력: {final_status['primary_pressure']:.1f} bar
    - 열출력: {final_status['thermal_power']:.1f} MW
    - 제어봉 위치: {final_status['control_rod_position']:.0f}% 삽입
    - SCRAM 상태: {'발생' if final_status['scram_triggered'] else '정상'}
    """)

    # Generate plots
    print("\n📊 운전 이력 그래프 생성 중...")
    reactor.plot_history()

    print("""
    💡 CrewAI 통합 실행:
    - reactor_crew.py 실행: AI 에이전트가 자동으로 원자로 운전
    - reactor_safety_monitor.py 실행: 실시간 안전 모니터링 대시보드

    📚 참고 문헌:
    - PWR Systems Manual (NRC)
    - IAEA Safety Standards
    - Nuclear Engineering Fundamentals
    """)


if __name__ == "__main__":
    main()