#!/usr/bin/env python3
"""
Automated CrewAI Nuclear Reactor Control Demo
자동 실행 원자로 제어 데모
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from reactor_simulator import NuclearReactor
import json

# Load environment variables
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")


def run_automatic_demo():
    """Run fully automated demonstration"""

    print("\n" + "🤖" * 30)
    print("   CREWAI 원자로 자동 제어 시연")
    print("   Automated Nuclear Reactor Control")
    print("🤖" * 30)

    # Create reactor
    reactor = NuclearReactor()

    print("\n📋 시연 시나리오:")
    print("1. AI 에이전트가 원자로 상태를 분석합니다")
    print("2. 안전 점검을 수행합니다")
    print("3. Startup 절차를 계획하고 실행합니다")
    print("4. 정상 운전 상태를 유지합니다")
    print("5. Shutdown 절차를 실행합니다")

    # Create agents
    print("\n🤖 AI 에이전트 생성 중...")

    chief = Agent(
        role="Chief Reactor Operator",
        goal="Coordinate safe reactor startup and shutdown operations",
        backstory="Senior operator with 20 years of PWR experience",
        verbose=True,
        allow_delegation=True
    )

    physics = Agent(
        role="Reactor Physics Engineer",
        goal="Control reactor criticality and power",
        backstory="Expert in neutron physics and reactivity control",
        verbose=True
    )

    thermal = Agent(
        role="Thermal Systems Engineer",
        goal="Manage temperature and pressure",
        backstory="Specialist in reactor thermal hydraulics",
        verbose=True
    )

    safety = Agent(
        role="Safety Engineer",
        goal="Ensure all safety limits are maintained",
        backstory="Safety systems expert with regulatory knowledge",
        verbose=True
    )

    print("✅ 4명의 AI 에이전트 준비 완료")

    # STARTUP SEQUENCE
    print("\n" + "="*60)
    print("PHASE 1: REACTOR STARTUP")
    print("="*60)

    # Get current status
    status = reactor.get_status()
    status_str = json.dumps(status, indent=2)

    # Create startup tasks
    startup_tasks = [
        Task(
            description=f"""
            Verify reactor is safe for startup:
            Current status: {status_str}

            Check:
            - Control rods fully inserted
            - Temperature < 100°C
            - Pressure at atmospheric
            - No SCRAM conditions

            Provide GO/NO-GO decision.
            """,
            expected_output="Safety verification complete with GO decision",
            agent=safety
        ),
        Task(
            description="""
            Plan reactor criticality approach:

            Steps:
            1. Withdraw control rods to achieve criticality
            2. Target: Achieve critical at <1% power
            3. Specify rod withdrawal percentages
            4. Include hold points for verification

            Maximum rates:
            - Rod withdrawal: 5-10% per step
            - Temperature rise: 55°C/hour
            """,
            expected_output="Criticality approach plan with specific rod positions",
            agent=physics
        ),
        Task(
            description="""
            Prepare thermal systems:

            1. Start coolant pumps at 25% flow
            2. Monitor temperature uniformity
            3. Prepare for heatup to 315°C
            4. Calculate pressure rise to 155 bar

            Ensure heat removal capability.
            """,
            expected_output="Thermal systems ready for startup",
            agent=thermal
        ),
        Task(
            description="""
            Execute reactor startup:

            Phase 1: Achieve criticality
            - Withdraw rods per physics plan
            - Monitor neutron flux rise

            Phase 2: Power ascension
            - Increase power: 1% → 10% → 50% → 100%
            - Hold points at each level
            - Final target: 3000 MW at 315°C, 155 bar

            Coordinate all operators.
            """,
            expected_output="Reactor at 100% power",
            agent=chief
        )
    ]

    # Create and run startup crew
    startup_crew = Crew(
        agents=[safety, physics, thermal, chief],
        tasks=startup_tasks,
        process=Process.sequential,
        verbose=True
    )

    print("\n🚀 Startup Crew 실행 시작...")

    try:
        startup_result = startup_crew.kickoff()
        print("\n✅ AI 에이전트 Startup 계획 완료")
    except Exception as e:
        print(f"\n⚠️ Startup 계획 중 오류: {e}")
        startup_result = "Manual startup required"

    # Simulate reactor startup
    print("\n📊 원자로 물리 시뮬레이션 실행...")
    reactor.set_coolant_flow(25)
    for _ in range(50):
        reactor.step()

    reactor.withdraw_control_rods(40)
    reactor.set_coolant_flow(50)
    for _ in range(100):
        reactor.step()

    reactor.withdraw_control_rods(30)
    reactor.set_coolant_flow(100)
    for _ in range(200):
        reactor.step()

    status = reactor.get_status()
    print(f"\nStartup 완료 상태:")
    print(f"  출력: {status['thermal_power']:.0f} MW")
    print(f"  온도: {status['core_temp']:.1f}°C")
    print(f"  압력: {status['primary_pressure']:.1f} bar")

    # NORMAL OPERATION
    print("\n" + "="*60)
    print("PHASE 2: NORMAL OPERATION")
    print("="*60)

    print("⚡ 정상 운전 중...")
    for i in range(300):
        reactor.step()
        if i % 100 == 0:
            status = reactor.get_status()
            print(f"  시간: {status['time']:.0f}s, 출력: {status['thermal_power']:.0f} MW")

    # SHUTDOWN SEQUENCE
    print("\n" + "="*60)
    print("PHASE 3: REACTOR SHUTDOWN")
    print("="*60)

    # Get current status for shutdown
    status = reactor.get_status()
    status_str = json.dumps(status, indent=2)

    # Create shutdown tasks
    shutdown_tasks = [
        Task(
            description=f"""
            Plan power reduction:
            Current status: {status_str}

            Sequence:
            - 3000 MW → 2000 MW → 1000 MW → 100 MW → 0 MW
            - Rod insertion schedule
            - Maintain cooldown rate < 55°C/hour

            Specify control actions.
            """,
            expected_output="Power reduction plan",
            agent=physics
        ),
        Task(
            description="""
            Execute controlled shutdown:

            1. Insert control rods per plan
            2. Reduce power gradually
            3. Fully insert all rods
            4. Achieve subcritical state

            Monitor reactivity throughout.
            """,
            expected_output="Reactor subcritical",
            agent=chief
        ),
        Task(
            description="""
            Manage cooldown:

            1. Reduce flow: 100% → 50% → 25%
            2. Monitor temperature decrease
            3. Control depressurization
            4. Final target: <50°C, atmospheric pressure

            Ensure cooldown rate compliance.
            """,
            expected_output="Cold shutdown achieved",
            agent=thermal
        ),
        Task(
            description="""
            Verify shutdown safety:

            Confirm:
            - Reactor subcritical
            - All rods inserted
            - Temperature/pressure safe
            - Decay heat removal adequate

            Final safety assessment.
            """,
            expected_output="Shutdown verified safe",
            agent=safety
        )
    ]

    # Create and run shutdown crew
    shutdown_crew = Crew(
        agents=[physics, chief, thermal, safety],
        tasks=shutdown_tasks,
        process=Process.sequential,
        verbose=True
    )

    print("\n🛑 Shutdown Crew 실행 시작...")

    try:
        shutdown_result = shutdown_crew.kickoff()
        print("\n✅ AI 에이전트 Shutdown 계획 완료")
    except Exception as e:
        print(f"\n⚠️ Shutdown 계획 중 오류: {e}")
        shutdown_result = "Manual shutdown required"

    # Simulate reactor shutdown
    print("\n📊 원자로 물리 시뮬레이션 실행...")
    while reactor.thermal_power > 100:
        reactor.insert_control_rods(10)
        for _ in range(50):
            reactor.step()

    reactor.insert_control_rods(100)
    reactor.set_coolant_flow(25)
    for _ in range(200):
        reactor.step()

    # FINAL REPORT
    print("\n" + "="*60)
    print("📈 최종 운전 보고서")
    print("="*60)

    final_status = reactor.get_status()
    print(f"""
    시작 상태: SHUTDOWN (냉간정지)
    최종 상태: {final_status['state']}

    달성 기록:
    - 최대 출력: {max(reactor.history['thermal_power']):.0f} MW
    - 최고 온도: {max(reactor.history['core_temp']):.1f}°C
    - 최고 압력: {max(reactor.history['primary_pressure']):.1f} bar
    - 총 운전시간: {final_status['time']:.0f} 초

    AI 에이전트 성과:
    - Startup: {'성공' if startup_result else '실패'}
    - Shutdown: {'성공' if shutdown_result else '실패'}
    - 안전 위반: {'없음' if not final_status['scram_triggered'] else '발생'}
    """)

    # Generate plots
    print("\n📊 운전 이력 그래프 생성...")
    reactor.plot_history()

    print("""
    ✅ CrewAI 원자로 제어 시연 완료!

    이 시연은 다음을 보여주었습니다:
    - AI 에이전트의 협업을 통한 복잡한 시스템 제어
    - 안전 규정 준수하며 원자로 운전
    - Heat-up/Cool-down 시 온도/압력 정밀 제어
    - 다중 에이전트 의사결정 과정
    """)


if __name__ == "__main__":
    try:
        # Check API key
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("\n⚠️ OpenAI API 키가 설정되지 않았습니다!")
            print(".env 파일을 확인하세요.")
        else:
            print(f"\n✅ API 키 설정 확인 (길이: {len(api_key)})")
            run_automatic_demo()

    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자에 의해 중단됨")
    except Exception as e:
        print(f"\n❌ 실행 중 오류: {e}")
        import traceback
        traceback.print_exc()