"""
Nuclear Reactor Simulator - Educational PWR Model
Simulates temperature, pressure, and power dynamics of a Pressurized Water Reactor
"""

import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import Dict, List, Tuple
import time
from enum import Enum
import random

class ReactorState(Enum):
    SHUTDOWN = "SHUTDOWN"
    STARTUP = "STARTUP"
    CRITICAL = "CRITICAL"
    POWER_OPERATION = "POWER_OPERATION"
    COOLDOWN = "COOLDOWN"
    SCRAM = "SCRAM"

@dataclass
class ReactorParameters:
    """Physical parameters of the PWR reactor"""
    # Thermal parameters
    max_thermal_power: float = 3000.0  # MW
    core_mass: float = 100000.0  # kg of fuel
    coolant_mass: float = 200000.0  # kg of coolant
    specific_heat_fuel: float = 300.0  # J/kg-K
    specific_heat_coolant: float = 5500.0  # J/kg-K

    # Operating limits
    max_core_temp: float = 325.0  # °C
    min_core_temp: float = 20.0  # °C
    normal_operating_temp: float = 315.0  # °C
    max_pressure: float = 160.0  # bar
    min_pressure: float = 1.0  # bar
    normal_operating_pressure: float = 155.0  # bar

    # Control parameters
    control_rod_worth: float = 0.1  # reactivity per percent insertion
    boron_worth: float = -10.0  # pcm/ppm
    temp_coefficient: float = -3.0  # pcm/°C
    pressure_coefficient: float = 0.5  # pcm/bar

    # Heat transfer coefficients
    fuel_to_coolant_htc: float = 10000.0  # W/m²-K
    coolant_to_secondary_htc: float = 5000.0  # W/m²-K
    heat_transfer_area: float = 5000.0  # m²

    # Time constants
    fuel_time_constant: float = 5.0  # seconds
    coolant_time_constant: float = 10.0  # seconds
    pressure_time_constant: float = 20.0  # seconds

class NuclearReactor:
    """PWR Nuclear Reactor Simulator"""

    def __init__(self):
        self.params = ReactorParameters()
        self.reset()

    def reset(self):
        """Initialize reactor to cold shutdown state"""
        self.state = ReactorState.SHUTDOWN
        self.time = 0.0
        self.dt = 0.1  # Time step in seconds

        # State variables
        self.core_temp = 20.0  # °C
        self.coolant_inlet_temp = 20.0  # °C
        self.coolant_outlet_temp = 20.0  # °C
        self.primary_pressure = 1.0  # bar
        self.secondary_pressure = 1.0  # bar

        # Control variables
        self.control_rod_position = 100.0  # % inserted (100 = fully inserted)
        self.boron_concentration = 1500.0  # ppm
        self.coolant_flow_rate = 0.0  # % of nominal
        self.feedwater_flow_rate = 0.0  # % of nominal

        # Reactor physics
        self.reactivity = 0.0  # pcm (1 pcm = 1e-5) - will be calculated
        self.neutron_flux = 1e-10  # relative
        self.thermal_power = 0.0  # MW

        # Safety systems
        self.scram_triggered = False
        self.safety_injection_active = False

        # History for plotting
        self.history = {
            'time': [],
            'core_temp': [],
            'coolant_outlet_temp': [],
            'primary_pressure': [],
            'thermal_power': [],
            'neutron_flux': [],
            'control_rod_position': [],
            'reactivity': []
        }

    def calculate_reactivity(self) -> float:
        """Calculate total reactivity from all sources"""
        # Control rod reactivity
        rod_reactivity = -self.params.control_rod_worth * self.control_rod_position * 100

        # Boron reactivity
        boron_reactivity = self.params.boron_worth * (self.boron_concentration - 1000)

        # Temperature feedback
        temp_feedback = self.params.temp_coefficient * (self.core_temp - 20.0)

        # Pressure feedback
        pressure_feedback = self.params.pressure_coefficient * (self.primary_pressure - 1.0)

        # Xenon poisoning (simplified)
        xenon_reactivity = -50.0 * (self.thermal_power / self.params.max_thermal_power)

        total_reactivity = (rod_reactivity + boron_reactivity +
                           temp_feedback + pressure_feedback + xenon_reactivity)

        return total_reactivity

    def update_neutron_flux(self):
        """Update neutron flux based on point kinetics"""
        # Simplified point kinetics equation
        beta = 0.0065  # Delayed neutron fraction
        lambda_precursor = 0.077  # Decay constant (1/s)
        generation_time = 1e-5  # seconds

        rho = self.reactivity * 1e-5  # Convert pcm to absolute

        # Check for prompt critical condition
        if rho >= beta:
            # Prompt critical - SCRAM immediately
            self.trigger_scram("Prompt critical detected!")
            return

        # Calculate reactor period
        if abs(beta - rho) > 1e-10:
            period = generation_time / (beta - rho)
        else:
            period = 1e10  # Very large period for near-critical

        # Update neutron flux
        if period > 0:
            # Subcritical or delayed critical
            self.neutron_flux *= np.exp(self.dt / period)
        else:
            # Flux decreasing (negative period means subcritical)
            self.neutron_flux *= np.exp(self.dt / abs(period))

        # Limit neutron flux
        self.neutron_flux = max(1e-10, min(1.2, self.neutron_flux))

    def update_thermal_power(self):
        """Update thermal power based on neutron flux"""
        # Power follows neutron flux with some delay
        target_power = self.neutron_flux * self.params.max_thermal_power
        power_rate = (target_power - self.thermal_power) / self.params.fuel_time_constant
        self.thermal_power += power_rate * self.dt
        self.thermal_power = max(0, min(self.params.max_thermal_power * 1.1, self.thermal_power))

    def update_temperatures(self):
        """Update core and coolant temperatures"""
        # Heat generation in core
        heat_generated = self.thermal_power * 1e6  # Convert MW to W

        # Heat transfer from fuel to coolant
        if self.coolant_flow_rate > 0:
            temp_diff = self.core_temp - self.coolant_outlet_temp
            heat_to_coolant = (self.params.fuel_to_coolant_htc *
                             self.params.heat_transfer_area * temp_diff *
                             (self.coolant_flow_rate / 100.0))
        else:
            heat_to_coolant = 0

        # Update core temperature
        core_heat_capacity = self.params.core_mass * self.params.specific_heat_fuel
        core_temp_rate = (heat_generated - heat_to_coolant) / core_heat_capacity
        self.core_temp += core_temp_rate * self.dt

        # Update coolant outlet temperature
        if self.coolant_flow_rate > 0:
            coolant_heat_capacity = self.params.coolant_mass * self.params.specific_heat_coolant
            coolant_temp_rise = heat_to_coolant / (coolant_heat_capacity * (self.coolant_flow_rate / 100.0))
            self.coolant_outlet_temp = self.coolant_inlet_temp + coolant_temp_rise * self.dt
        else:
            # Natural circulation (very limited)
            self.coolant_outlet_temp += (self.core_temp - self.coolant_outlet_temp) * 0.001 * self.dt

        # Limit temperatures
        self.core_temp = max(self.params.min_core_temp,
                           min(self.params.max_core_temp * 1.2, self.core_temp))
        self.coolant_outlet_temp = max(self.params.min_core_temp,
                                      min(self.params.max_core_temp, self.coolant_outlet_temp))

    def update_pressure(self):
        """Update primary circuit pressure based on temperature"""
        # Simplified pressure-temperature relationship
        if self.state in [ReactorState.POWER_OPERATION, ReactorState.CRITICAL, ReactorState.STARTUP]:
            # Pressurizer maintains pressure
            target_pressure = (self.params.normal_operating_pressure *
                             (self.coolant_outlet_temp / self.params.normal_operating_temp))
            pressure_rate = (target_pressure - self.primary_pressure) / self.params.pressure_time_constant
            self.primary_pressure += pressure_rate * self.dt
        else:
            # Natural pressure based on temperature
            self.primary_pressure = 1.0 + (self.coolant_outlet_temp - 20.0) * 1.5

        # Limit pressure
        self.primary_pressure = max(self.params.min_pressure,
                                   min(self.params.max_pressure * 1.1, self.primary_pressure))

    def check_safety_limits(self):
        """Check safety parameters and trigger protective actions"""
        # Temperature limits
        if self.core_temp > self.params.max_core_temp:
            self.trigger_scram(f"Core temperature high: {self.core_temp:.1f}°C")

        # Pressure limits
        if self.primary_pressure > self.params.max_pressure:
            self.trigger_scram(f"Primary pressure high: {self.primary_pressure:.1f} bar")
        # Only check low pressure if reactor is at significant power
        elif self.primary_pressure < 100.0 and self.thermal_power > 1000.0:
            self.trigger_scram(f"Primary pressure low: {self.primary_pressure:.1f} bar")

        # Power limits
        if self.thermal_power > self.params.max_thermal_power * 1.05:
            self.trigger_scram(f"Thermal power high: {self.thermal_power:.1f} MW")

        # Reactivity limits
        if self.reactivity > 500:  # 500 pcm
            self.trigger_scram(f"Reactivity high: {self.reactivity:.1f} pcm")

    def trigger_scram(self, reason: str):
        """Emergency shutdown of reactor"""
        if not self.scram_triggered:
            print(f"⚠️  SCRAM TRIGGERED: {reason}")
            self.scram_triggered = True
            self.state = ReactorState.SCRAM
            self.control_rod_position = 100.0  # Fully insert all control rods
            self.safety_injection_active = True

    def withdraw_control_rods(self, percent: float):
        """Withdraw control rods by specified percentage"""
        if self.scram_triggered:
            print("Cannot withdraw rods - SCRAM active")
            return

        self.control_rod_position = max(0, self.control_rod_position - percent)

    def insert_control_rods(self, percent: float):
        """Insert control rods by specified percentage"""
        self.control_rod_position = min(100, self.control_rod_position + percent)

    def set_coolant_flow(self, flow_percent: float):
        """Set reactor coolant pump flow rate"""
        self.coolant_flow_rate = max(0, min(100, flow_percent))

    def adjust_boron_concentration(self, delta_ppm: float):
        """Adjust boron concentration in coolant"""
        self.boron_concentration = max(0, min(2000, self.boron_concentration + delta_ppm))

    def step(self):
        """Advance simulation by one time step"""
        # Update reactor physics
        self.reactivity = self.calculate_reactivity()
        self.update_neutron_flux()
        self.update_thermal_power()

        # Update thermal hydraulics
        self.update_temperatures()
        self.update_pressure()

        # Check safety limits
        self.check_safety_limits()

        # Update state
        self.update_state()

        # Record history
        self.record_history()

        # Advance time
        self.time += self.dt

    def update_state(self):
        """Update reactor operational state"""
        if self.scram_triggered:
            self.state = ReactorState.SCRAM
        elif self.thermal_power < 1.0:
            if self.core_temp < 100:
                self.state = ReactorState.SHUTDOWN
            else:
                self.state = ReactorState.COOLDOWN
        elif self.thermal_power < 10.0:
            self.state = ReactorState.STARTUP
        elif self.thermal_power < 100.0:
            self.state = ReactorState.CRITICAL
        else:
            self.state = ReactorState.POWER_OPERATION

    def record_history(self):
        """Record current state to history"""
        self.history['time'].append(self.time)
        self.history['core_temp'].append(self.core_temp)
        self.history['coolant_outlet_temp'].append(self.coolant_outlet_temp)
        self.history['primary_pressure'].append(self.primary_pressure)
        self.history['thermal_power'].append(self.thermal_power)
        self.history['neutron_flux'].append(self.neutron_flux * 100)  # Convert to percentage
        self.history['control_rod_position'].append(self.control_rod_position)
        self.history['reactivity'].append(self.reactivity)

    def get_status(self) -> Dict:
        """Get current reactor status"""
        return {
            'state': self.state.value,
            'time': self.time,
            'core_temp': self.core_temp,
            'coolant_outlet_temp': self.coolant_outlet_temp,
            'primary_pressure': self.primary_pressure,
            'thermal_power': self.thermal_power,
            'neutron_flux': self.neutron_flux,
            'control_rod_position': self.control_rod_position,
            'boron_concentration': self.boron_concentration,
            'coolant_flow_rate': self.coolant_flow_rate,
            'reactivity': self.reactivity,
            'scram_triggered': self.scram_triggered
        }

    def plot_history(self):
        """Plot reactor parameters over time"""
        fig, axes = plt.subplots(4, 2, figsize=(15, 12))
        fig.suptitle('Nuclear Reactor Operation History', fontsize=16)

        # Temperature plot
        axes[0, 0].plot(self.history['time'], self.history['core_temp'], 'r-', label='Core')
        axes[0, 0].plot(self.history['time'], self.history['coolant_outlet_temp'], 'b-', label='Coolant Out')
        axes[0, 0].axhline(y=self.params.max_core_temp, color='r', linestyle='--', alpha=0.5)
        axes[0, 0].set_ylabel('Temperature (°C)')
        axes[0, 0].set_xlabel('Time (s)')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        axes[0, 0].set_title('Temperatures')

        # Pressure plot
        axes[0, 1].plot(self.history['time'], self.history['primary_pressure'], 'g-')
        axes[0, 1].axhline(y=self.params.normal_operating_pressure, color='g', linestyle='--', alpha=0.5)
        axes[0, 1].axhline(y=self.params.max_pressure, color='r', linestyle='--', alpha=0.5)
        axes[0, 1].set_ylabel('Pressure (bar)')
        axes[0, 1].set_xlabel('Time (s)')
        axes[0, 1].grid(True, alpha=0.3)
        axes[0, 1].set_title('Primary Pressure')

        # Power plot
        axes[1, 0].plot(self.history['time'], self.history['thermal_power'], 'orange')
        axes[1, 0].axhline(y=self.params.max_thermal_power, color='r', linestyle='--', alpha=0.5)
        axes[1, 0].set_ylabel('Thermal Power (MW)')
        axes[1, 0].set_xlabel('Time (s)')
        axes[1, 0].grid(True, alpha=0.3)
        axes[1, 0].set_title('Thermal Power')

        # Neutron flux plot (log scale)
        axes[1, 1].semilogy(self.history['time'], self.history['neutron_flux'], 'purple')
        axes[1, 1].set_ylabel('Neutron Flux (%)')
        axes[1, 1].set_xlabel('Time (s)')
        axes[1, 1].grid(True, alpha=0.3)
        axes[1, 1].set_title('Neutron Flux (Log Scale)')

        # Control rod position
        axes[2, 0].plot(self.history['time'], self.history['control_rod_position'], 'brown')
        axes[2, 0].set_ylabel('Rod Position (% inserted)')
        axes[2, 0].set_xlabel('Time (s)')
        axes[2, 0].set_ylim([-5, 105])
        axes[2, 0].grid(True, alpha=0.3)
        axes[2, 0].set_title('Control Rod Position')

        # Reactivity
        axes[2, 1].plot(self.history['time'], self.history['reactivity'], 'cyan')
        axes[2, 1].axhline(y=0, color='black', linestyle='-', alpha=0.5)
        axes[2, 1].set_ylabel('Reactivity (pcm)')
        axes[2, 1].set_xlabel('Time (s)')
        axes[2, 1].grid(True, alpha=0.3)
        axes[2, 1].set_title('Total Reactivity')

        # Power vs Temperature
        axes[3, 0].scatter(self.history['core_temp'], self.history['thermal_power'],
                         c=self.history['time'], cmap='viridis', s=1)
        axes[3, 0].set_xlabel('Core Temperature (°C)')
        axes[3, 0].set_ylabel('Thermal Power (MW)')
        axes[3, 0].grid(True, alpha=0.3)
        axes[3, 0].set_title('Power-Temperature Map')

        # Pressure vs Temperature
        axes[3, 1].scatter(self.history['coolant_outlet_temp'], self.history['primary_pressure'],
                         c=self.history['time'], cmap='viridis', s=1)
        axes[3, 1].set_xlabel('Coolant Temperature (°C)')
        axes[3, 1].set_ylabel('Primary Pressure (bar)')
        axes[3, 1].grid(True, alpha=0.3)
        axes[3, 1].set_title('Pressure-Temperature Map')

        plt.tight_layout()
        plt.savefig('reactor_operation_history.png', dpi=150)
        plt.show()

    def perform_startup_sequence(self):
        """Automated reactor startup sequence"""
        print("\n🚀 Starting Reactor Startup Sequence...")

        # Phase 1: Initial conditions
        print("Phase 1: Establishing initial conditions")
        self.set_coolant_flow(10)  # Start coolant pumps at low speed
        for _ in range(100):
            self.step()

        # Phase 2: Heat up primary circuit
        print("Phase 2: Heating primary circuit")
        self.withdraw_control_rods(30)  # Withdraw to 70% inserted
        target_temp = 150
        while self.coolant_outlet_temp < target_temp and not self.scram_triggered:
            self.step()
            if self.time % 100 < self.dt:
                print(f"  Coolant temp: {self.coolant_outlet_temp:.1f}°C, "
                      f"Pressure: {self.primary_pressure:.1f} bar")

        # Phase 3: Increase coolant flow and pressure
        print("Phase 3: Increasing coolant flow and pressure")
        self.set_coolant_flow(50)
        for _ in range(500):
            self.step()

        # Phase 4: Approach criticality
        print("Phase 4: Approaching criticality")
        self.withdraw_control_rods(20)  # Withdraw to 50% inserted
        while self.thermal_power < 10 and not self.scram_triggered:
            self.step()
            if self.reactivity > -100:  # Close to critical
                break

        # Phase 5: Go critical
        print("Phase 5: Achieving criticality")
        self.set_coolant_flow(75)
        self.withdraw_control_rods(15)  # Withdraw to 35% inserted
        while self.thermal_power < 100 and not self.scram_triggered:
            self.step()
            if self.time % 100 < self.dt:
                print(f"  Power: {self.thermal_power:.1f} MW, "
                      f"Reactivity: {self.reactivity:.1f} pcm")

        # Phase 6: Power ascension
        print("Phase 6: Power ascension to full power")
        self.set_coolant_flow(100)
        power_levels = [500, 1000, 1500, 2000, 2500, 3000]

        for target_power in power_levels:
            print(f"  Ascending to {target_power} MW...")
            while self.thermal_power < target_power * 0.95 and not self.scram_triggered:
                # Fine control with small rod movements
                if self.thermal_power < target_power * 0.9:
                    self.withdraw_control_rods(0.5)
                self.step()

                # Stabilization period
                if abs(self.thermal_power - target_power) < 50:
                    for _ in range(100):
                        self.step()
                    break

        print(f"\n✅ Startup sequence complete!")
        print(f"Final state: {self.state.value}")
        print(f"Core temperature: {self.core_temp:.1f}°C")
        print(f"Primary pressure: {self.primary_pressure:.1f} bar")
        print(f"Thermal power: {self.thermal_power:.1f} MW")

    def perform_shutdown_sequence(self):
        """Automated reactor shutdown sequence"""
        print("\n🛑 Starting Reactor Shutdown Sequence...")

        # Phase 1: Reduce power gradually
        print("Phase 1: Reducing reactor power")
        power_levels = [2000, 1000, 500, 100, 10]

        for target_power in power_levels:
            print(f"  Reducing to {target_power} MW...")
            while self.thermal_power > target_power and not self.scram_triggered:
                self.insert_control_rods(0.5)
                self.step()

                if self.time % 100 < self.dt:
                    print(f"    Power: {self.thermal_power:.1f} MW")

        # Phase 2: Full rod insertion
        print("Phase 2: Fully inserting control rods")
        self.insert_control_rods(100)
        for _ in range(500):
            self.step()

        # Phase 3: Cooldown
        print("Phase 3: Cooling down primary circuit")
        cooldown_flow_rates = [75, 50, 25, 10]

        for flow_rate in cooldown_flow_rates:
            print(f"  Coolant flow: {flow_rate}%")
            self.set_coolant_flow(flow_rate)
            for _ in range(1000):
                self.step()
                if self.time % 200 < self.dt:
                    print(f"    Core temp: {self.core_temp:.1f}°C, "
                          f"Pressure: {self.primary_pressure:.1f} bar")

        # Phase 4: Cold shutdown
        print("Phase 4: Achieving cold shutdown")
        self.set_coolant_flow(0)
        while self.core_temp > 50:
            self.step()

        print(f"\n✅ Shutdown sequence complete!")
        print(f"Final state: {self.state.value}")
        print(f"Core temperature: {self.core_temp:.1f}°C")
        print(f"Thermal power: {self.thermal_power:.1f} MW")


if __name__ == "__main__":
    # Create reactor instance
    reactor = NuclearReactor()

    print("=" * 60)
    print("       NUCLEAR REACTOR SIMULATOR - PWR MODEL")
    print("=" * 60)

    # Demonstrate startup sequence
    reactor.perform_startup_sequence()

    # Run at power for a while
    print("\n⚡ Running at full power...")
    for _ in range(2000):
        reactor.step()

    # Demonstrate shutdown sequence
    reactor.perform_shutdown_sequence()

    # Plot results
    print("\n📊 Generating operational plots...")
    reactor.plot_history()