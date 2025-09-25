"""
Nuclear Reactor Control Crew using CrewAI
Educational simulation of reactor operators using AI agents
"""

from crewai import Agent, Task, Crew, Process
from crewai.tools import BaseTool
from typing import Dict, Any, List
import json
from reactor_simulator import NuclearReactor, ReactorState
import matplotlib.pyplot as plt
import time


class ReactorMonitorTool(BaseTool):
    """Tool for monitoring reactor parameters"""
    name: str = "Reactor Monitor"
    description: str = "Monitors reactor temperature, pressure, power, and other critical parameters"

    def __init__(self, reactor: NuclearReactor):
        super().__init__()
        self.reactor = reactor

    def _run(self, parameter: str = "all") -> str:
        """Get reactor status"""
        status = self.reactor.get_status()

        if parameter == "all":
            return json.dumps(status, indent=2)
        elif parameter in status:
            return f"{parameter}: {status[parameter]}"
        else:
            return f"Unknown parameter: {parameter}"


class ReactorControlTool(BaseTool):
    """Tool for controlling reactor operations"""
    name: str = "Reactor Control"
    description: str = "Controls reactor rod position, coolant flow, and boron concentration"

    def __init__(self, reactor: NuclearReactor):
        super().__init__()
        self.reactor = reactor

    def _run(self, action: str) -> str:
        """Execute control action"""
        parts = action.split()
        command = parts[0].lower() if parts else ""

        try:
            if command == "withdraw_rods":
                percent = float(parts[1]) if len(parts) > 1 else 1.0
                self.reactor.withdraw_control_rods(percent)
                return f"Control rods withdrawn by {percent}%"

            elif command == "insert_rods":
                percent = float(parts[1]) if len(parts) > 1 else 1.0
                self.reactor.insert_control_rods(percent)
                return f"Control rods inserted by {percent}%"

            elif command == "set_flow":
                flow = float(parts[1]) if len(parts) > 1 else 50.0
                self.reactor.set_coolant_flow(flow)
                return f"Coolant flow set to {flow}%"

            elif command == "adjust_boron":
                delta = float(parts[1]) if len(parts) > 1 else 0.0
                self.reactor.adjust_boron_concentration(delta)
                return f"Boron concentration adjusted by {delta} ppm"

            elif command == "scram":
                self.reactor.trigger_scram("Operator initiated SCRAM")
                return "SCRAM initiated!"

            else:
                return f"Unknown command: {command}. Available: withdraw_rods, insert_rods, set_flow, adjust_boron, scram"

        except Exception as e:
            return f"Control action failed: {str(e)}"


class ReactorSimulationTool(BaseTool):
    """Tool for advancing reactor simulation"""
    name: str = "Simulation Step"
    description: str = "Advances the reactor simulation by specified time steps"

    def __init__(self, reactor: NuclearReactor):
        super().__init__()
        self.reactor = reactor

    def _run(self, steps: str = "10") -> str:
        """Run simulation steps"""
        try:
            num_steps = int(steps)
            initial_state = self.reactor.get_status()

            for _ in range(num_steps):
                self.reactor.step()

            final_state = self.reactor.get_status()

            return f"Simulation advanced {num_steps} steps. State: {final_state['state']}, Power: {final_state['thermal_power']:.1f} MW, Core Temp: {final_state['core_temp']:.1f}°C"
        except Exception as e:
            return f"Simulation step failed: {str(e)}"


class ReactorAnalysisTool(BaseTool):
    """Tool for analyzing reactor trends and anomalies"""
    name: str = "Reactor Analysis"
    description: str = "Analyzes reactor parameter trends and identifies potential issues"

    def __init__(self, reactor: NuclearReactor):
        super().__init__()
        self.reactor = reactor

    def _run(self, analysis_type: str = "trend") -> str:
        """Perform reactor analysis"""
        history = self.reactor.history

        if len(history['time']) < 10:
            return "Insufficient data for analysis"

        if analysis_type == "trend":
            # Analyze recent trends
            recent_power = history['thermal_power'][-100:] if len(history['thermal_power']) > 100 else history['thermal_power']
            recent_temp = history['core_temp'][-100:] if len(history['core_temp']) > 100 else history['core_temp']

            power_trend = "increasing" if recent_power[-1] > recent_power[0] else "decreasing" if recent_power[-1] < recent_power[0] else "stable"
            temp_trend = "increasing" if recent_temp[-1] > recent_temp[0] else "decreasing" if recent_temp[-1] < recent_temp[0] else "stable"

            return f"Power trend: {power_trend}, Temperature trend: {temp_trend}"

        elif analysis_type == "stability":
            # Check stability
            recent_reactivity = history['reactivity'][-50:] if len(history['reactivity']) > 50 else history['reactivity']
            reactivity_variance = max(recent_reactivity) - min(recent_reactivity)

            if reactivity_variance < 10:
                stability = "Very stable"
            elif reactivity_variance < 50:
                stability = "Stable"
            elif reactivity_variance < 100:
                stability = "Marginally stable"
            else:
                stability = "Unstable - attention required"

            return f"Reactor stability: {stability} (reactivity variance: {reactivity_variance:.1f} pcm)"

        elif analysis_type == "efficiency":
            status = self.reactor.get_status()
            if status['thermal_power'] > 0:
                temp_efficiency = (status['core_temp'] - status['coolant_outlet_temp']) / status['core_temp'] * 100
                return f"Thermal efficiency: {temp_efficiency:.1f}%"
            else:
                return "Reactor not generating power"

        else:
            return f"Unknown analysis type: {analysis_type}"


def create_reactor_control_crew(reactor: NuclearReactor):
    """Create a crew of AI agents for reactor control"""

    # Initialize tools
    monitor_tool = ReactorMonitorTool(reactor)
    control_tool = ReactorControlTool(reactor)
    simulation_tool = ReactorSimulationTool(reactor)
    analysis_tool = ReactorAnalysisTool(reactor)

    # Chief Reactor Operator
    chief_operator = Agent(
        role="Chief Reactor Operator",
        goal="Safely manage reactor operations and coordinate team activities",
        backstory="""You are an experienced nuclear reactor operator with 20 years of experience.
        You are responsible for overall reactor safety and coordinating the control room team.
        You make critical decisions about reactor power changes and emergency responses.""",
        verbose=True,
        allow_delegation=True,
        tools=[monitor_tool, control_tool, simulation_tool]
    )

    # Reactor Physics Engineer
    physics_engineer = Agent(
        role="Reactor Physics Engineer",
        goal="Monitor and control reactor neutronics and reactivity",
        backstory="""You are a nuclear engineer specializing in reactor physics.
        You calculate reactivity changes, monitor neutron flux, and recommend control rod positions.
        You ensure the reactor maintains criticality safely.""",
        verbose=True,
        allow_delegation=False,
        tools=[monitor_tool, analysis_tool, simulation_tool]
    )

    # Thermal Systems Operator
    thermal_operator = Agent(
        role="Thermal Systems Operator",
        goal="Manage reactor cooling systems and thermal parameters",
        backstory="""You are responsible for the reactor's thermal hydraulic systems.
        You monitor temperatures, pressures, and coolant flow rates.
        You ensure efficient heat removal and prevent thermal stress.""",
        verbose=True,
        allow_delegation=False,
        tools=[monitor_tool, control_tool, simulation_tool]
    )

    # Safety Systems Engineer
    safety_engineer = Agent(
        role="Safety Systems Engineer",
        goal="Monitor safety parameters and ensure protective systems are ready",
        backstory="""You are a safety specialist focused on reactor protection.
        You continuously monitor safety limits and ensure all protective systems are operational.
        You have the authority to recommend immediate shutdown if safety is compromised.""",
        verbose=True,
        allow_delegation=False,
        tools=[monitor_tool, analysis_tool, control_tool]
    )

    return chief_operator, physics_engineer, thermal_operator, safety_engineer


def create_startup_tasks(chief, physics, thermal, safety):
    """Create tasks for reactor startup sequence"""

    # Task 1: Pre-startup checks
    pre_startup_check = Task(
        description="""Perform comprehensive pre-startup safety checks:
        1. Verify all control rods are fully inserted
        2. Check primary coolant system pressure and temperature
        3. Confirm all safety systems are operational
        4. Verify reactor is in safe shutdown state
        Report any issues that would prevent safe startup.""",
        expected_output="Pre-startup checklist completed with all systems verified safe",
        agent=safety
    )

    # Task 2: Initial criticality approach
    criticality_approach = Task(
        description="""Plan and execute approach to criticality:
        1. Calculate required control rod withdrawal for criticality
        2. Monitor neutron flux and reactivity
        3. Withdraw control rods in small increments (5% at a time)
        4. Stop when reactor approaches critical (reactivity near 0 pcm)
        5. Stabilize at low power (<1% rated power)""",
        expected_output="Reactor critical at low power with stable operation",
        agent=physics
    )

    # Task 3: Primary system heatup
    primary_heatup = Task(
        description="""Heat up the primary coolant system:
        1. Start reactor coolant pumps at 25% flow
        2. Monitor primary temperature rise rate (max 55°C/hour)
        3. Gradually increase flow to 50% as temperature rises
        4. Target temperature: 280°C
        5. Monitor and control pressure (target: 155 bar)""",
        expected_output="Primary system at normal operating temperature and pressure",
        agent=thermal
    )

    # Task 4: Power ascension
    power_ascension = Task(
        description="""Coordinate power ascension to full power:
        1. Increase power in steps: 10%, 25%, 50%, 75%, 100%
        2. Hold at each power level for stabilization
        3. Monitor all parameters (temperature, pressure, neutron flux)
        4. Adjust control rods and boron as needed
        5. Verify stable operation at each power level
        Target: 3000 MW thermal power""",
        expected_output="Reactor at 100% power with all parameters stable",
        agent=chief
    )

    return [pre_startup_check, criticality_approach, primary_heatup, power_ascension]


def create_shutdown_tasks(chief, physics, thermal, safety):
    """Create tasks for reactor shutdown sequence"""

    # Task 1: Power reduction
    power_reduction = Task(
        description="""Coordinate controlled power reduction:
        1. Reduce power in steps: 75%, 50%, 25%, 10%, 5%
        2. Insert control rods gradually (2-3% at a time)
        3. Monitor reactivity and neutron flux
        4. Maintain stable operation at each power level
        5. Add boron if needed for long-term shutdown""",
        expected_output="Reactor power reduced to minimum level",
        agent=chief
    )

    # Task 2: Reactor shutdown
    reactor_shutdown = Task(
        description="""Complete reactor shutdown:
        1. Fully insert all control rods
        2. Verify reactor is subcritical (negative reactivity)
        3. Monitor neutron flux decay
        4. Increase boron concentration to shutdown margin
        5. Verify reactor remains subcritical""",
        expected_output="Reactor fully shutdown and subcritical",
        agent=physics
    )

    # Task 3: Cooldown
    system_cooldown = Task(
        description="""Cool down primary system:
        1. Reduce coolant flow to 25%
        2. Monitor cooldown rate (max 55°C/hour)
        3. Control pressure reduction
        4. Target: <100°C and atmospheric pressure
        5. Maintain natural circulation if pumps stop""",
        expected_output="Primary system cooled to safe temperature",
        agent=thermal
    )

    # Task 4: Post-shutdown verification
    post_shutdown = Task(
        description="""Verify safe shutdown conditions:
        1. Confirm reactor remains subcritical
        2. Verify decay heat removal is adequate
        3. Check all safety systems remain available
        4. Document shutdown parameters
        5. Prepare for maintenance mode""",
        expected_output="Reactor in safe cold shutdown state",
        agent=safety
    )

    return [power_reduction, reactor_shutdown, system_cooldown, post_shutdown]


def create_emergency_response_tasks(chief, physics, thermal, safety):
    """Create tasks for emergency response scenarios"""

    # Task 1: Anomaly detection
    anomaly_detection = Task(
        description="""Monitor for abnormal conditions:
        1. Check for unexpected reactivity changes
        2. Monitor temperature and pressure deviations
        3. Analyze parameter trends for anomalies
        4. Identify any safety limit approaches
        5. Report all findings immediately""",
        expected_output="Anomaly assessment with recommended actions",
        agent=safety
    )

    # Task 2: Emergency assessment
    emergency_assessment = Task(
        description="""Assess severity and required response:
        1. Determine if immediate SCRAM is needed
        2. Evaluate which systems are affected
        3. Calculate time to safety limits
        4. Identify mitigation options
        5. Recommend response strategy""",
        expected_output="Emergency classification and response plan",
        agent=chief
    )

    # Task 3: Emergency response execution
    emergency_response = Task(
        description="""Execute emergency response:
        1. Initiate required protective actions
        2. Insert control rods as needed
        3. Adjust coolant flow for heat removal
        4. Monitor critical parameters continuously
        5. Verify response effectiveness""",
        expected_output="Emergency response completed successfully",
        agent=physics
    )

    # Task 4: Stabilization
    stabilization = Task(
        description="""Stabilize reactor after emergency:
        1. Ensure adequate cooling is maintained
        2. Verify reactor is in safe state
        3. Monitor for secondary effects
        4. Prepare for recovery or shutdown
        5. Document event and response""",
        expected_output="Reactor stabilized in safe configuration",
        agent=thermal
    )

    return [anomaly_detection, emergency_assessment, emergency_response, stabilization]


class ReactorOperationSimulation:
    """Main simulation controller for reactor operations with CrewAI"""

    def __init__(self):
        self.reactor = NuclearReactor()
        self.crews = {}
        self.initialize_crews()

    def initialize_crews(self):
        """Initialize all operational crews"""
        chief, physics, thermal, safety = create_reactor_control_crew(self.reactor)

        # Startup crew
        startup_tasks = create_startup_tasks(chief, physics, thermal, safety)
        self.crews['startup'] = Crew(
            agents=[chief, physics, thermal, safety],
            tasks=startup_tasks,
            process=Process.sequential,
            verbose=True
        )

        # Shutdown crew
        shutdown_tasks = create_shutdown_tasks(chief, physics, thermal, safety)
        self.crews['shutdown'] = Crew(
            agents=[chief, physics, thermal, safety],
            tasks=shutdown_tasks,
            process=Process.sequential,
            verbose=True
        )

        # Emergency crew
        emergency_tasks = create_emergency_response_tasks(chief, physics, thermal, safety)
        self.crews['emergency'] = Crew(
            agents=[chief, physics, thermal, safety],
            tasks=emergency_tasks,
            process=Process.hierarchical,
            manager_agent=chief,
            verbose=True
        )

    def run_startup_sequence(self):
        """Execute AI-controlled startup sequence"""
        print("\n" + "=" * 60)
        print("🤖 AI CREW REACTOR STARTUP SEQUENCE")
        print("=" * 60)

        # Reset reactor
        self.reactor.reset()

        # Run startup crew
        result = self.crews['startup'].kickoff()

        # Run simulation steps between crew actions
        for _ in range(100):
            self.reactor.step()

        print("\n📊 Startup Result:")
        print(result)

        return result

    def run_shutdown_sequence(self):
        """Execute AI-controlled shutdown sequence"""
        print("\n" + "=" * 60)
        print("🤖 AI CREW REACTOR SHUTDOWN SEQUENCE")
        print("=" * 60)

        # Ensure reactor is at power
        if self.reactor.thermal_power < 1000:
            print("⚠️  Reactor must be at power for shutdown sequence")
            return None

        # Run shutdown crew
        result = self.crews['shutdown'].kickoff()

        # Run simulation steps between crew actions
        for _ in range(100):
            self.reactor.step()

        print("\n📊 Shutdown Result:")
        print(result)

        return result

    def run_emergency_drill(self, scenario="high_temperature"):
        """Execute emergency response drill"""
        print("\n" + "=" * 60)
        print("🚨 AI CREW EMERGENCY RESPONSE DRILL")
        print(f"Scenario: {scenario}")
        print("=" * 60)

        # Create emergency scenario
        if scenario == "high_temperature":
            self.reactor.core_temp = 320.0  # Near limit
        elif scenario == "high_pressure":
            self.reactor.primary_pressure = 158.0  # Near limit
        elif scenario == "reactivity_excursion":
            self.reactor.reactivity = 400.0  # High positive reactivity

        # Run emergency crew
        result = self.crews['emergency'].kickoff()

        # Run simulation to see response
        for _ in range(100):
            self.reactor.step()

        print("\n📊 Emergency Response Result:")
        print(result)

        return result

    def run_full_cycle(self):
        """Run complete startup-operation-shutdown cycle"""
        print("\n" + "🎯" * 30)
        print("FULL REACTOR OPERATION CYCLE WITH AI CREW")
        print("🎯" * 30)

        # Startup
        print("\n1️⃣ STARTUP PHASE")
        self.run_startup_sequence()

        # Run at power
        print("\n2️⃣ POWER OPERATION PHASE")
        print("Running at full power for 1000 time steps...")
        for i in range(1000):
            self.reactor.step()
            if i % 200 == 0:
                status = self.reactor.get_status()
                print(f"  t={status['time']:.1f}s: Power={status['thermal_power']:.0f}MW, "
                      f"Temp={status['core_temp']:.1f}°C, State={status['state']}")

        # Emergency drill
        print("\n3️⃣ EMERGENCY DRILL PHASE")
        self.run_emergency_drill("high_temperature")

        # Shutdown
        print("\n4️⃣ SHUTDOWN PHASE")
        self.run_shutdown_sequence()

        # Generate report
        self.generate_operation_report()

    def generate_operation_report(self):
        """Generate comprehensive operation report"""
        print("\n" + "=" * 60)
        print("📈 REACTOR OPERATION REPORT")
        print("=" * 60)

        # Plot operation history
        self.reactor.plot_history()

        # Calculate statistics
        history = self.reactor.history
        if len(history['time']) > 0:
            avg_power = sum(history['thermal_power']) / len(history['thermal_power'])
            max_temp = max(history['core_temp'])
            max_pressure = max(history['primary_pressure'])
            total_time = history['time'][-1]

            print(f"\n📊 Operation Statistics:")
            print(f"  Total operation time: {total_time:.1f} seconds")
            print(f"  Average power output: {avg_power:.1f} MW")
            print(f"  Peak core temperature: {max_temp:.1f}°C")
            print(f"  Peak pressure: {max_pressure:.1f} bar")
            print(f"  Final state: {self.reactor.state.value}")

            # Check for any safety violations
            safety_events = []
            for i, temp in enumerate(history['core_temp']):
                if temp > self.reactor.params.max_core_temp:
                    safety_events.append(f"High temperature at t={history['time'][i]:.1f}s")

            if safety_events:
                print(f"\n⚠️  Safety Events:")
                for event in safety_events[:5]:  # Show first 5 events
                    print(f"    - {event}")
            else:
                print(f"\n✅ No safety violations recorded")


def main():
    """Main function to run the reactor simulation with CrewAI"""
    print("\n" + "⚛️" * 30)
    print("   NUCLEAR REACTOR AI CONTROL SYSTEM")
    print("   Educational Simulation with CrewAI")
    print("⚛️" * 30)

    # Create simulation
    sim = ReactorOperationSimulation()

    while True:
        print("\n" + "-" * 40)
        print("Select Operation Mode:")
        print("1. Run Full Cycle (Startup → Operation → Shutdown)")
        print("2. Startup Sequence Only")
        print("3. Shutdown Sequence Only")
        print("4. Emergency Drill")
        print("5. Manual Reactor Control")
        print("6. View Last Operation Report")
        print("0. Exit")
        print("-" * 40)

        choice = input("\nEnter choice (0-6): ").strip()

        if choice == "1":
            sim.run_full_cycle()
        elif choice == "2":
            sim.run_startup_sequence()
        elif choice == "3":
            # Bring reactor to power first
            print("Preparing reactor at power...")
            sim.reactor.perform_startup_sequence()
            sim.run_shutdown_sequence()
        elif choice == "4":
            scenarios = ["high_temperature", "high_pressure", "reactivity_excursion"]
            print("\nSelect emergency scenario:")
            for i, scenario in enumerate(scenarios, 1):
                print(f"{i}. {scenario.replace('_', ' ').title()}")
            scenario_choice = input("Enter choice (1-3): ").strip()
            if scenario_choice in ["1", "2", "3"]:
                sim.run_emergency_drill(scenarios[int(scenario_choice) - 1])
        elif choice == "5":
            print("\nManual control mode - Use reactor methods directly")
            print("Example: sim.reactor.withdraw_control_rods(10)")
            print("Type 'done' to return to menu")
            while True:
                cmd = input(">>> ").strip()
                if cmd.lower() == "done":
                    break
                try:
                    eval(cmd)
                except Exception as e:
                    print(f"Error: {e}")
        elif choice == "6":
            sim.generate_operation_report()
        elif choice == "0":
            print("\n👋 Shutting down AI Control System...")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()