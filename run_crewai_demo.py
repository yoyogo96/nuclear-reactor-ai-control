#!/usr/bin/env python3
"""
CrewAI Nuclear Reactor Control Demo
AI 에이전트를 통한 원자로 자동 운전
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set OpenAI API key
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

from reactor_simulator import NuclearReactor
from reactor_crew import ReactorOperationSimulation


def main():
    print("\n" + "🤖" * 30)
    print("   CREWAI 원자로 제어 시스템")
    print("   AI 에이전트 자동 운전 시연")
    print("🤖" * 30)

    print("""
    CrewAI 에이전트 역할:
    1. Chief Reactor Operator - 전체 운전 조정
    2. Physics Engineer - 중성자 물리 제어
    3. Thermal Operator - 열수력 시스템 관리
    4. Safety Engineer - 안전 감시

    시연 내용:
    - 원자로 Startup (냉간정지 → 전출력)
    - 정상 운전
    - 비상 대응
    - 원자로 Shutdown (전출력 → 냉간정지)
    """)

    # Create simulation
    print("\n🔧 시뮬레이션 초기화 중...")
    sim = ReactorOperationSimulation()
    print("✅ 시뮬레이션 준비 완료")

    # Menu
    while True:
        print("\n" + "-" * 50)
        print("원자로 운전 모드 선택:")
        print("1. 전체 사이클 (Startup → Operation → Shutdown)")
        print("2. Startup 시퀀스")
        print("3. Shutdown 시퀀스")
        print("4. 비상 대응 훈련")
        print("5. 수동 제어 모드")
        print("0. 종료")
        print("-" * 50)

        choice = input("\n선택 (0-5): ").strip()

        if choice == "1":
            print("\n" + "🎯" * 20)
            print("전체 운전 사이클 시작")
            print("🎯" * 20)

            try:
                # Reset reactor
                sim.reactor.reset()

                print("\n1️⃣ STARTUP 단계")
                print("AI 에이전트가 원자로를 기동합니다...")
                sim.run_startup_sequence()

                print("\n2️⃣ 정상 운전 단계")
                print("전출력 운전 중...")
                for i in range(500):
                    sim.reactor.step()
                    if i % 100 == 0:
                        status = sim.reactor.get_status()
                        print(f"  시간: {status['time']:.1f}s, 출력: {status['thermal_power']:.0f}MW")

                print("\n3️⃣ SHUTDOWN 단계")
                print("AI 에이전트가 원자로를 정지합니다...")
                sim.run_shutdown_sequence()

                print("\n✅ 전체 사이클 완료!")
                sim.generate_operation_report()

            except Exception as e:
                print(f"\n❌ 오류 발생: {e}")
                print("API 키를 확인하거나 네트워크 연결을 점검하세요.")

        elif choice == "2":
            print("\n🚀 Startup 시퀀스 실행")
            try:
                sim.reactor.reset()
                sim.run_startup_sequence()
                print("\n✅ Startup 완료!")
            except Exception as e:
                print(f"\n❌ 오류 발생: {e}")

        elif choice == "3":
            print("\n🛑 Shutdown 시퀀스 실행")
            try:
                # 먼저 원자로를 전출력 상태로
                print("원자로를 전출력 상태로 준비 중...")
                sim.reactor.reset()
                sim.reactor.perform_startup_sequence()

                # Shutdown 실행
                sim.run_shutdown_sequence()
                print("\n✅ Shutdown 완료!")
            except Exception as e:
                print(f"\n❌ 오류 발생: {e}")

        elif choice == "4":
            print("\n🚨 비상 대응 훈련")
            scenarios = {
                "1": ("high_temperature", "고온 이상"),
                "2": ("high_pressure", "고압 이상"),
                "3": ("reactivity_excursion", "반응도 급증")
            }

            print("\n시나리오 선택:")
            for key, (_, desc) in scenarios.items():
                print(f"{key}. {desc}")

            scenario_choice = input("선택 (1-3): ").strip()
            if scenario_choice in scenarios:
                scenario, desc = scenarios[scenario_choice]
                print(f"\n시나리오: {desc}")
                try:
                    sim.run_emergency_drill(scenario)
                    print("\n✅ 비상 대응 완료!")
                except Exception as e:
                    print(f"\n❌ 오류 발생: {e}")

        elif choice == "5":
            print("\n🎮 수동 제어 모드")
            print("명령어 예시:")
            print("  sim.reactor.withdraw_control_rods(10)")
            print("  sim.reactor.set_coolant_flow(50)")
            print("  sim.reactor.get_status()")
            print("  'done' 입력시 메뉴로 복귀")

            while True:
                cmd = input(">>> ").strip()
                if cmd.lower() == "done":
                    break
                try:
                    result = eval(cmd)
                    if result is not None:
                        print(result)
                except Exception as e:
                    print(f"오류: {e}")

        elif choice == "0":
            print("\n👋 시스템 종료...")
            break

        else:
            print("잘못된 선택입니다.")


if __name__ == "__main__":
    try:
        # Check if API key is set
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key or api_key == "your-api-key-here":
            print("\n⚠️  경고: OpenAI API 키가 설정되지 않았습니다.")
            print("CrewAI 에이전트 기능이 제한될 수 있습니다.")
            print("\n대신 기본 시뮬레이터를 실행합니다...")

            # Run basic simulator instead
            from reactor_simulator import NuclearReactor
            reactor = NuclearReactor()
            reactor.perform_startup_sequence()
            reactor.perform_shutdown_sequence()
            reactor.plot_history()
        else:
            print(f"\n✅ API 키 설정 확인")
            print(f"   키 길이: {len(api_key)} 문자")
            main()

    except Exception as e:
        print(f"\n❌ 프로그램 실행 중 오류 발생:")
        print(f"   {e}")
        print("\n해결 방법:")
        print("1. pip install -r requirements.txt 실행")
        print("2. OpenAI API 키 확인")
        print("3. 네트워크 연결 확인")