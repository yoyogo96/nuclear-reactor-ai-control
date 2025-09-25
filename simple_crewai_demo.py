#!/usr/bin/env python3
"""
Simplified CrewAI Nuclear Reactor Control Demo
간소화된 CrewAI 원자로 제어 데모
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from reactor_simulator import NuclearReactor
import json

# Load environment variables
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")


class ReactorControlSystem:
    """Simplified reactor control with CrewAI agents"""

    def __init__(self):
        self.reactor = NuclearReactor()
        self.setup_agents()

    def setup_agents(self):
        """Create AI agents for reactor control"""

        # Chief Reactor Operator
        self.chief_operator = Agent(
            role="Chief Reactor Operator",
            goal="Safely manage nuclear reactor operations and coordinate control activities",
            backstory="""You are an experienced nuclear reactor operator with 20 years of experience
            managing PWR reactors. You are responsible for overall reactor safety and making critical
            decisions about power changes, temperature control, and emergency responses. You coordinate
            with other operators to ensure safe and efficient reactor operation.""",
            verbose=True,
            allow_delegation=True
        )

        # Reactor Physics Engineer
        self.physics_engineer = Agent(
            role="Reactor Physics Engineer",
            goal="Monitor and control reactor neutronics, reactivity, and power distribution",
            backstory="""You are a nuclear engineer specializing in reactor physics and neutronics.
            You calculate reactivity changes, monitor neutron flux, recommend control rod positions,
            and ensure the reactor maintains criticality safely. You understand the relationships
            between temperature, pressure, and reactivity.""",
            verbose=True,
            allow_delegation=False
        )

        # Thermal Systems Operator
        self.thermal_operator = Agent(
            role="Thermal Systems Operator",
            goal="Manage reactor cooling systems and maintain optimal thermal conditions",
            backstory="""You are responsible for the reactor's thermal hydraulic systems.
            You monitor core temperatures, coolant flow rates, and heat removal systems.
            You ensure efficient heat transfer while preventing thermal stress and maintaining
            temperatures within safe operating limits.""",
            verbose=True,
            allow_delegation=False
        )

        # Safety Systems Engineer
        self.safety_engineer = Agent(
            role="Safety Systems Engineer",
            goal="Monitor safety parameters and ensure all protective systems are operational",
            backstory="""You are a safety specialist focused on reactor protection systems.
            You continuously monitor safety limits, verify protective systems are ready,
            and have the authority to recommend immediate shutdown if safety is compromised.
            You ensure compliance with all safety regulations and procedures.""",
            verbose=True,
            allow_delegation=False
        )

    def create_startup_crew(self):
        """Create crew for reactor startup"""

        # Task 1: Pre-startup safety check
        safety_check = Task(
            description="""Perform comprehensive pre-startup safety verification:
            Current reactor status: {status}

            Required checks:
            1. Verify control rods are fully inserted (100%)
            2. Check coolant system pressure is atmospheric
            3. Confirm core temperature is below 100°C
            4. Verify all safety systems are operational
            5. Ensure no SCRAM conditions exist

            Report any issues that would prevent safe startup.
            Provide clear GO/NO-GO decision for startup.""".format(
                status=json.dumps(self.reactor.get_status(), indent=2)
            ),
            expected_output="Pre-startup safety checklist completed with GO/NO-GO decision",
            agent=self.safety_engineer
        )

        # Task 2: Develop startup plan
        startup_plan = Task(
            description="""Develop detailed reactor startup plan:

            Create step-by-step procedure for:
            1. Initial criticality approach (control rod withdrawal sequence)
            2. Low power physics tests
            3. Power ascension to 100% (3000 MW thermal)

            Include:
            - Control rod withdrawal percentages
            - Hold points for verification
            - Temperature and pressure targets
            - Coolant flow requirements

            Ensure compliance with:
            - Maximum temperature rise rate: 55°C/hour
            - Maximum pressure rise rate: proportional to temperature
            - Reactivity addition rate limits""",
            expected_output="Detailed startup procedure with specific control actions",
            agent=self.physics_engineer
        )

        # Task 3: Execute thermal system preparation
        thermal_prep = Task(
            description="""Prepare thermal systems for reactor startup:

            Actions required:
            1. Start reactor coolant pumps at minimum flow (25%)
            2. Verify natural circulation capability
            3. Monitor temperature uniformity
            4. Prepare for controlled heatup
            5. Calculate expected pressure rise

            Target conditions:
            - Initial temperature: 20-50°C
            - Initial pressure: 1-10 bar
            - Flow rate: 25-50% initially, increase with power

            Monitor and report thermal parameters throughout preparation.""",
            expected_output="Thermal systems prepared with initial conditions established",
            agent=self.thermal_operator
        )

        # Task 4: Coordinate startup execution
        startup_execution = Task(
            description="""Coordinate and execute reactor startup:

            Based on the safety verification and startup plan, execute:

            Phase 1 - Criticality:
            - Withdraw control rods in 5-10% increments
            - Monitor reactivity and neutron flux
            - Achieve criticality at <1% power

            Phase 2 - Low Power Operation:
            - Stabilize at 1-10% power
            - Verify nuclear instrumentation
            - Check temperature coefficients

            Phase 3 - Power Ascension:
            - Increase power in steps: 10%, 25%, 50%, 75%, 100%
            - Hold at each level for stabilization
            - Monitor all parameters

            Target: 3000 MW thermal at 315°C, 155 bar

            Document all control actions taken.""",
            expected_output="Reactor at full power with all parameters stable",
            agent=self.chief_operator
        )

        # Create and return crew
        crew = Crew(
            agents=[self.safety_engineer, self.physics_engineer,
                   self.thermal_operator, self.chief_operator],
            tasks=[safety_check, startup_plan, thermal_prep, startup_execution],
            process=Process.sequential,
            verbose=True
        )

        return crew

    def create_shutdown_crew(self):
        """Create crew for reactor shutdown"""

        # Task 1: Shutdown planning
        shutdown_plan = Task(
            description="""Plan controlled reactor shutdown:
            Current status: {status}

            Develop shutdown sequence:
            1. Power reduction steps (100% → 75% → 50% → 25% → 10% → 0%)
            2. Control rod insertion schedule
            3. Boron addition if needed
            4. Expected temperature and pressure changes

            Ensure compliance with:
            - Maximum cooldown rate: 55°C/hour
            - Maintain subcritical margin
            - Preserve natural circulation""".format(
                status=json.dumps(self.reactor.get_status(), indent=2)
            ),
            expected_output="Detailed shutdown plan with control actions",
            agent=self.physics_engineer
        )

        # Task 2: Execute power reduction
        power_reduction = Task(
            description="""Execute controlled power reduction:

            Actions:
            1. Insert control rods gradually (2-5% at a time)
            2. Monitor reactivity changes
            3. Maintain stable operation at each power level
            4. Add boron if needed for long-term shutdown

            Power reduction sequence:
            - 3000 MW → 2000 MW: Insert rods slowly
            - 2000 MW → 1000 MW: Continue insertion
            - 1000 MW → 100 MW: Increase insertion rate
            - 100 MW → 0 MW: Full insertion

            Monitor neutron flux and ensure controlled decrease.""",
            expected_output="Power successfully reduced to zero",
            agent=self.chief_operator
        )

        # Task 3: Cooldown management
        cooldown_task = Task(
            description="""Manage reactor cooldown:

            After reactor shutdown:
            1. Reduce coolant flow gradually (100% → 50% → 25%)
            2. Monitor cooldown rate (<55°C/hour)
            3. Control depressurization
            4. Maintain adequate decay heat removal

            Target conditions:
            - Temperature: <50°C
            - Pressure: Atmospheric
            - Maintain subcritical state

            Report cooldown progress and any issues.""",
            expected_output="Reactor in cold shutdown condition",
            agent=self.thermal_operator
        )

        # Task 4: Post-shutdown verification
        shutdown_verify = Task(
            description="""Verify safe shutdown conditions:

            Confirm:
            1. Reactor is subcritical (negative reactivity)
            2. All control rods fully inserted
            3. Temperature and pressure within limits
            4. Decay heat removal adequate
            5. All safety systems available

            Document final reactor state and prepare for maintenance mode.""",
            expected_output="Shutdown verification complete, reactor safe",
            agent=self.safety_engineer
        )

        # Create and return crew
        crew = Crew(
            agents=[self.physics_engineer, self.chief_operator,
                   self.thermal_operator, self.safety_engineer],
            tasks=[shutdown_plan, power_reduction, cooldown_task, shutdown_verify],
            process=Process.sequential,
            verbose=True
        )

        return crew

    def run_startup(self):
        """Execute AI-controlled reactor startup"""
        print("\n" + "="*60)
        print("🤖 AI CREW REACTOR STARTUP")
        print("="*60)

        # Reset reactor
        self.reactor.reset()
        print(f"Initial state: {self.reactor.state.value}")

        # Create and run startup crew
        crew = self.create_startup_crew()

        try:
            print("\n🚀 Starting AI-controlled startup sequence...")
            result = crew.kickoff()

            # Simulate reactor response
            print("\n📊 Simulating reactor physics...")
            self.simulate_startup()

            print("\n✅ Startup complete!")
            print(f"Final status:")
            status = self.reactor.get_status()
            print(f"  Power: {status['thermal_power']:.0f} MW")
            print(f"  Temperature: {status['core_temp']:.1f}°C")
            print(f"  Pressure: {status['primary_pressure']:.1f} bar")
            print(f"  State: {status['state']}")

            return result

        except Exception as e:
            print(f"\n❌ Startup failed: {e}")
            return None

    def run_shutdown(self):
        """Execute AI-controlled reactor shutdown"""
        print("\n" + "="*60)
        print("🤖 AI CREW REACTOR SHUTDOWN")
        print("="*60)

        # Ensure reactor is at power
        if self.reactor.thermal_power < 1000:
            print("⚠️ Reactor must be at power for shutdown")
            print("Running startup first...")
            self.simulate_startup()

        print(f"Initial power: {self.reactor.thermal_power:.0f} MW")

        # Create and run shutdown crew
        crew = self.create_shutdown_crew()

        try:
            print("\n🛑 Starting AI-controlled shutdown sequence...")
            result = crew.kickoff()

            # Simulate reactor response
            print("\n📊 Simulating reactor physics...")
            self.simulate_shutdown()

            print("\n✅ Shutdown complete!")
            print(f"Final status:")
            status = self.reactor.get_status()
            print(f"  Power: {status['thermal_power']:.0f} MW")
            print(f"  Temperature: {status['core_temp']:.1f}°C")
            print(f"  Pressure: {status['primary_pressure']:.1f} bar")
            print(f"  State: {status['state']}")

            return result

        except Exception as e:
            print(f"\n❌ Shutdown failed: {e}")
            return None

    def simulate_startup(self):
        """Simulate reactor startup physics"""
        # Phase 1: Initial conditions
        self.reactor.set_coolant_flow(25)
        for _ in range(50):
            self.reactor.step()

        # Phase 2: Approach criticality
        self.reactor.withdraw_control_rods(40)  # 60% inserted
        self.reactor.set_coolant_flow(50)
        for _ in range(100):
            self.reactor.step()

        # Phase 3: Power ascension
        self.reactor.withdraw_control_rods(30)  # 30% inserted
        self.reactor.set_coolant_flow(100)
        for _ in range(200):
            self.reactor.step()

        # Phase 4: Stabilize at power
        while self.reactor.thermal_power < 2500:
            self.reactor.withdraw_control_rods(2)
            for _ in range(50):
                self.reactor.step()

    def simulate_shutdown(self):
        """Simulate reactor shutdown physics"""
        # Phase 1: Power reduction
        while self.reactor.thermal_power > 100:
            self.reactor.insert_control_rods(10)
            for _ in range(50):
                self.reactor.step()

        # Phase 2: Full shutdown
        self.reactor.insert_control_rods(100)
        for _ in range(100):
            self.reactor.step()

        # Phase 3: Cooldown
        self.reactor.set_coolant_flow(25)
        for _ in range(200):
            self.reactor.step()

    def generate_report(self):
        """Generate operation report"""
        print("\n" + "="*60)
        print("📈 OPERATION REPORT")
        print("="*60)

        history = self.reactor.history
        if len(history['time']) > 0:
            print(f"\nOperation Statistics:")
            print(f"  Total time: {history['time'][-1]:.1f} seconds")
            print(f"  Peak power: {max(history['thermal_power']):.0f} MW")
            print(f"  Peak temperature: {max(history['core_temp']):.1f}°C")
            print(f"  Peak pressure: {max(history['primary_pressure']):.1f} bar")

            # Check for safety events
            scram_count = sum(1 for i in range(1, len(history['time']))
                            if history['control_rod_position'][i] == 100 and
                            history['control_rod_position'][i-1] < 100)

            if scram_count > 0:
                print(f"\n⚠️ Safety Events: {scram_count} SCRAM(s) occurred")
            else:
                print(f"\n✅ No safety violations")

        # Generate plots
        self.reactor.plot_history()


def main():
    print("\n" + "🤖" * 30)
    print("   CREWAI 원자로 제어 시스템")
    print("   간소화된 AI 에이전트 데모")
    print("🤖" * 30)

    # Check API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("\n⚠️ OpenAI API 키가 설정되지 않았습니다!")
        print("환경 변수를 확인하세요.")
        return

    print(f"\n✅ API 키 확인 (길이: {len(api_key)})")

    # Create control system
    control = ReactorControlSystem()

    while True:
        print("\n" + "-"*50)
        print("운전 모드 선택:")
        print("1. Startup 시연")
        print("2. Shutdown 시연")
        print("3. 전체 사이클 (Startup + Shutdown)")
        print("4. 운전 보고서 생성")
        print("0. 종료")
        print("-"*50)

        choice = input("\n선택: ").strip()

        if choice == "1":
            control.run_startup()

        elif choice == "2":
            control.run_shutdown()

        elif choice == "3":
            print("\n🔄 전체 사이클 실행")
            control.reactor.reset()
            control.run_startup()
            print("\n⏸️ 정상 운전 중...")
            for _ in range(300):
                control.reactor.step()
            control.run_shutdown()
            control.generate_report()

        elif choice == "4":
            control.generate_report()

        elif choice == "0":
            print("\n👋 종료합니다.")
            break

        else:
            print("잘못된 선택입니다.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자에 의해 중단됨")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        print("\n해결 방법:")
        print("1. OpenAI API 키 확인")
        print("2. 네트워크 연결 확인")
        print("3. pip install crewai 실행")