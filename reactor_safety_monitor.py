"""
Real-time Safety Monitoring Dashboard for Nuclear Reactor
Provides comprehensive safety parameter monitoring and automated responses
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.patches import Rectangle, Circle
import numpy as np
from datetime import datetime
import warnings
from reactor_simulator import NuclearReactor, ReactorState


class SafetyMonitorDashboard:
    """Real-time safety monitoring system for reactor operations"""

    def __init__(self, reactor: NuclearReactor):
        self.reactor = reactor
        self.fig = None
        self.axes = None
        self.safety_violations = []
        self.warning_history = []

        # Safety thresholds
        self.safety_limits = {
            'core_temp': {
                'normal': (280, 315),
                'warning': (315, 320),
                'alarm': (320, 325),
                'scram': 325
            },
            'pressure': {
                'normal': (140, 155),
                'warning': (155, 158),
                'alarm': (158, 160),
                'scram': 160
            },
            'power': {
                'normal': (0, 3000),
                'warning': (3000, 3150),
                'alarm': (3150, 3300),
                'scram': 3300
            },
            'reactivity': {
                'normal': (-200, 200),
                'warning': (200, 400),
                'alarm': (400, 500),
                'scram': 500
            },
            'coolant_flow': {
                'normal': (75, 100),
                'warning': (50, 75),
                'alarm': (25, 50),
                'scram': 25
            }
        }

    def get_safety_status(self, parameter: str, value: float) -> str:
        """Determine safety status for a parameter"""
        limits = self.safety_limits.get(parameter)
        if not limits:
            return "unknown"

        if parameter == 'coolant_flow':
            # Coolant flow has inverse logic (lower is worse)
            if value >= limits['normal'][0]:
                return "normal"
            elif value >= limits['warning'][0]:
                return "warning"
            elif value >= limits['alarm'][0]:
                return "alarm"
            else:
                return "critical"
        else:
            # Normal parameters (higher is worse)
            normal_range = limits['normal']
            warning_range = limits['warning']
            alarm_range = limits['alarm']
            scram_limit = limits['scram']

            if normal_range[0] <= value <= normal_range[1]:
                return "normal"
            elif warning_range[0] <= value <= warning_range[1]:
                return "warning"
            elif alarm_range[0] <= value <= alarm_range[1]:
                return "alarm"
            elif value >= scram_limit:
                return "critical"
            else:
                return "below_normal"

    def check_safety_conditions(self) -> Dict[str, Any]:
        """Comprehensive safety check of all parameters"""
        status = self.reactor.get_status()
        safety_report = {
            'timestamp': datetime.now().isoformat(),
            'overall_status': 'normal',
            'parameters': {},
            'actions_required': []
        }

        # Check each critical parameter
        checks = [
            ('core_temp', status['core_temp'], '°C'),
            ('pressure', status['primary_pressure'], 'bar'),
            ('power', status['thermal_power'], 'MW'),
            ('reactivity', status['reactivity'], 'pcm'),
            ('coolant_flow', status['coolant_flow_rate'], '%')
        ]

        critical_count = 0
        alarm_count = 0
        warning_count = 0

        for param_name, value, unit in checks:
            safety_status = self.get_safety_status(param_name, value)
            safety_report['parameters'][param_name] = {
                'value': value,
                'unit': unit,
                'status': safety_status
            }

            # Count severity levels
            if safety_status == 'critical':
                critical_count += 1
                safety_report['actions_required'].append(
                    f"CRITICAL: {param_name} at {value:.1f}{unit} - Immediate SCRAM required!"
                )
            elif safety_status == 'alarm':
                alarm_count += 1
                safety_report['actions_required'].append(
                    f"ALARM: {param_name} at {value:.1f}{unit} - Corrective action needed"
                )
            elif safety_status == 'warning':
                warning_count += 1
                safety_report['actions_required'].append(
                    f"WARNING: {param_name} at {value:.1f}{unit} - Monitor closely"
                )

        # Determine overall status
        if critical_count > 0:
            safety_report['overall_status'] = 'CRITICAL'
        elif alarm_count > 0:
            safety_report['overall_status'] = 'ALARM'
        elif warning_count > 0:
            safety_report['overall_status'] = 'WARNING'
        else:
            safety_report['overall_status'] = 'NORMAL'

        # Additional safety checks
        self.check_rate_of_change(safety_report, status)
        self.check_parameter_correlations(safety_report, status)

        return safety_report

    def check_rate_of_change(self, report: Dict, status: Dict):
        """Check if parameters are changing too rapidly"""
        history = self.reactor.history

        if len(history['time']) < 10:
            return

        # Check temperature rate of change
        recent_temps = history['core_temp'][-10:]
        temp_rate = (recent_temps[-1] - recent_temps[0]) / (10 * self.reactor.dt)  # °C/s

        if abs(temp_rate) > 1.0:  # More than 1°C/s
            report['actions_required'].append(
                f"RAPID CHANGE: Core temperature changing at {temp_rate:.2f}°C/s"
            )
            if report['overall_status'] == 'NORMAL':
                report['overall_status'] = 'WARNING'

        # Check power rate of change
        recent_power = history['thermal_power'][-10:]
        power_rate = (recent_power[-1] - recent_power[0]) / (10 * self.reactor.dt)  # MW/s

        if abs(power_rate) > 50:  # More than 50 MW/s
            report['actions_required'].append(
                f"RAPID CHANGE: Power changing at {power_rate:.1f}MW/s"
            )
            if report['overall_status'] == 'NORMAL':
                report['overall_status'] = 'WARNING'

    def check_parameter_correlations(self, report: Dict, status: Dict):
        """Check for abnormal parameter correlations"""
        # Temperature-Pressure correlation
        expected_pressure = 1.0 + (status['coolant_outlet_temp'] - 20.0) * 1.5
        pressure_deviation = abs(status['primary_pressure'] - expected_pressure)

        if pressure_deviation > 20:
            report['actions_required'].append(
                f"ANOMALY: Pressure-temperature mismatch (deviation: {pressure_deviation:.1f} bar)"
            )

        # Power-Temperature correlation
        if status['thermal_power'] > 100:
            expected_temp = 280 + (status['thermal_power'] / 3000) * 35
            temp_deviation = abs(status['core_temp'] - expected_temp)

            if temp_deviation > 15:
                report['actions_required'].append(
                    f"ANOMALY: Power-temperature mismatch (deviation: {temp_deviation:.1f}°C)"
                )

    def create_dashboard(self):
        """Create the monitoring dashboard layout"""
        self.fig = plt.figure(figsize=(16, 10))
        self.fig.suptitle('Nuclear Reactor Safety Monitoring System', fontsize=16, fontweight='bold')

        # Create grid layout
        gs = self.fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)

        self.axes = {
            'status': self.fig.add_subplot(gs[0, :2]),
            'temp_gauge': self.fig.add_subplot(gs[1, 0]),
            'pressure_gauge': self.fig.add_subplot(gs[1, 1]),
            'power_gauge': self.fig.add_subplot(gs[1, 2]),
            'reactivity_gauge': self.fig.add_subplot(gs[1, 3]),
            'temp_trend': self.fig.add_subplot(gs[2, :2]),
            'power_trend': self.fig.add_subplot(gs[2, 2:]),
            'rod_position': self.fig.add_subplot(gs[3, 0]),
            'safety_matrix': self.fig.add_subplot(gs[3, 1:3]),
            'alerts': self.fig.add_subplot(gs[0, 2:]),
            'flow_diagram': self.fig.add_subplot(gs[3, 3])
        }

    def draw_gauge(self, ax, value: float, limits: Dict, title: str, unit: str):
        """Draw a circular gauge for a parameter"""
        ax.clear()
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-1.5, 1.5)
        ax.set_aspect('equal')
        ax.axis('off')

        # Draw gauge sectors
        theta = np.linspace(0.75 * np.pi, 2.25 * np.pi, 100)

        # Normal range (green)
        normal_start = 0.75 * np.pi
        normal_end = 1.25 * np.pi
        ax.fill_between(np.cos(theta), np.sin(theta),
                       where=(theta >= normal_start) & (theta <= normal_end),
                       color='green', alpha=0.3)

        # Warning range (yellow)
        warning_start = 1.25 * np.pi
        warning_end = 1.75 * np.pi
        ax.fill_between(np.cos(theta), np.sin(theta),
                       where=(theta >= warning_start) & (theta <= warning_end),
                       color='yellow', alpha=0.3)

        # Alarm range (orange)
        alarm_start = 1.75 * np.pi
        alarm_end = 2.0 * np.pi
        ax.fill_between(np.cos(theta), np.sin(theta),
                       where=(theta >= alarm_start) & (theta <= alarm_end),
                       color='orange', alpha=0.3)

        # Critical range (red)
        critical_start = 2.0 * np.pi
        critical_end = 2.25 * np.pi
        ax.fill_between(np.cos(theta), np.sin(theta),
                       where=(theta >= critical_start) & (theta <= critical_end),
                       color='red', alpha=0.3)

        # Draw gauge outline
        circle = Circle((0, 0), 1, fill=False, edgecolor='black', linewidth=2)
        ax.add_patch(circle)

        # Calculate needle position
        min_val = limits['normal'][0] * 0.8
        max_val = limits['scram'] * 1.1
        normalized = (value - min_val) / (max_val - min_val)
        needle_angle = 0.75 * np.pi + normalized * 1.5 * np.pi

        # Draw needle
        needle_x = [0, 0.8 * np.cos(needle_angle)]
        needle_y = [0, 0.8 * np.sin(needle_angle)]
        ax.plot(needle_x, needle_y, 'black', linewidth=3)
        ax.plot(0, 0, 'ko', markersize=10)

        # Add title and value
        ax.text(0, -1.3, title, ha='center', fontweight='bold')
        ax.text(0, 0.3, f'{value:.1f} {unit}', ha='center', fontsize=12)

    def draw_rod_position(self, ax):
        """Draw control rod position indicator"""
        ax.clear()
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 100)
        ax.set_ylabel('Position (% inserted)')
        ax.set_title('Control Rods')

        # Draw rod positions
        rod_positions = [self.reactor.control_rod_position] * 5  # Simulate 5 rod banks

        for i, pos in enumerate(rod_positions):
            # Rod shaft
            ax.add_patch(Rectangle((i*2 + 0.5, 0), 1, 100,
                                  facecolor='lightgray', edgecolor='black'))
            # Rod position
            ax.add_patch(Rectangle((i*2 + 0.5, 0), 1, pos,
                                  facecolor='darkgray', edgecolor='black'))

        ax.set_xticks(range(1, 10, 2))
        ax.set_xticklabels(['A', 'B', 'C', 'D', 'E'])
        ax.grid(True, axis='y', alpha=0.3)

    def draw_safety_matrix(self, ax):
        """Draw safety parameter matrix"""
        ax.clear()
        ax.set_xlim(0, 5)
        ax.set_ylim(0, 5)
        ax.axis('off')
        ax.set_title('Safety Parameter Matrix')

        parameters = ['Temp', 'Press', 'Power', 'React', 'Flow']
        status = self.reactor.get_status()
        values = [
            self.get_safety_status('core_temp', status['core_temp']),
            self.get_safety_status('pressure', status['primary_pressure']),
            self.get_safety_status('power', status['thermal_power']),
            self.get_safety_status('reactivity', status['reactivity']),
            self.get_safety_status('coolant_flow', status['coolant_flow_rate'])
        ]

        colors = {
            'normal': 'green',
            'below_normal': 'lightblue',
            'warning': 'yellow',
            'alarm': 'orange',
            'critical': 'red',
            'unknown': 'gray'
        }

        for i, (param, val) in enumerate(zip(parameters, values)):
            color = colors.get(val, 'gray')
            rect = Rectangle((i, 2), 0.9, 2, facecolor=color, edgecolor='black', linewidth=2)
            ax.add_patch(rect)
            ax.text(i + 0.45, 3, param, ha='center', va='center', fontweight='bold')
            ax.text(i + 0.45, 1, val.upper(), ha='center', va='center', fontsize=8)

    def update_dashboard(self, frame):
        """Update dashboard with current reactor state"""
        # Run simulation step
        self.reactor.step()

        # Get current status
        status = self.reactor.get_status()
        safety_report = self.check_safety_conditions()

        # Update status display
        self.axes['status'].clear()
        self.axes['status'].axis('off')
        self.axes['status'].text(0.5, 0.8, f"Reactor State: {status['state']}",
                                ha='center', fontsize=14, fontweight='bold')
        self.axes['status'].text(0.5, 0.5, f"Overall Safety: {safety_report['overall_status']}",
                                ha='center', fontsize=12)

        color_map = {
            'NORMAL': 'green',
            'WARNING': 'yellow',
            'ALARM': 'orange',
            'CRITICAL': 'red'
        }
        bg_color = color_map.get(safety_report['overall_status'], 'white')
        self.axes['status'].add_patch(Rectangle((0, 0), 1, 1, facecolor=bg_color, alpha=0.2))

        # Update gauges
        self.draw_gauge(self.axes['temp_gauge'], status['core_temp'],
                       self.safety_limits['core_temp'], 'Core Temperature', '°C')
        self.draw_gauge(self.axes['pressure_gauge'], status['primary_pressure'],
                       self.safety_limits['pressure'], 'Primary Pressure', 'bar')
        self.draw_gauge(self.axes['power_gauge'], status['thermal_power'],
                       self.safety_limits['power'], 'Thermal Power', 'MW')
        self.draw_gauge(self.axes['reactivity_gauge'], status['reactivity'],
                       self.safety_limits['reactivity'], 'Reactivity', 'pcm')

        # Update trends
        history = self.reactor.history
        if len(history['time']) > 0:
            # Temperature trend
            self.axes['temp_trend'].clear()
            self.axes['temp_trend'].plot(history['time'][-500:], history['core_temp'][-500:],
                                        'r-', label='Core')
            self.axes['temp_trend'].plot(history['time'][-500:], history['coolant_outlet_temp'][-500:],
                                        'b-', label='Coolant')
            self.axes['temp_trend'].axhline(y=self.safety_limits['core_temp']['scram'],
                                           color='red', linestyle='--', alpha=0.5)
            self.axes['temp_trend'].set_xlabel('Time (s)')
            self.axes['temp_trend'].set_ylabel('Temperature (°C)')
            self.axes['temp_trend'].legend(loc='upper left')
            self.axes['temp_trend'].grid(True, alpha=0.3)

            # Power trend
            self.axes['power_trend'].clear()
            self.axes['power_trend'].plot(history['time'][-500:], history['thermal_power'][-500:],
                                         'orange', linewidth=2)
            self.axes['power_trend'].axhline(y=self.safety_limits['power']['scram'],
                                            color='red', linestyle='--', alpha=0.5)
            self.axes['power_trend'].set_xlabel('Time (s)')
            self.axes['power_trend'].set_ylabel('Power (MW)')
            self.axes['power_trend'].grid(True, alpha=0.3)

        # Update control rod position
        self.draw_rod_position(self.axes['rod_position'])

        # Update safety matrix
        self.draw_safety_matrix(self.axes['safety_matrix'])

        # Update alerts
        self.axes['alerts'].clear()
        self.axes['alerts'].axis('off')
        self.axes['alerts'].set_title('Active Alerts', fontweight='bold')

        if safety_report['actions_required']:
            for i, action in enumerate(safety_report['actions_required'][:5]):
                color = 'red' if 'CRITICAL' in action else 'orange' if 'ALARM' in action else 'yellow'
                self.axes['alerts'].text(0.05, 0.9 - i*0.15, f"• {action}",
                                        fontsize=9, color=color, va='top')
        else:
            self.axes['alerts'].text(0.5, 0.5, "No active alerts",
                                    ha='center', va='center', color='green')

        # Update flow diagram
        self.axes['flow_diagram'].clear()
        self.axes['flow_diagram'].axis('off')
        self.axes['flow_diagram'].set_title('Coolant Flow', fontweight='bold')

        # Simple flow indicator
        flow_level = status['coolant_flow_rate'] / 100
        self.axes['flow_diagram'].add_patch(Rectangle((0.2, 0.1), 0.6, 0.8,
                                                     facecolor='lightblue', edgecolor='black'))
        self.axes['flow_diagram'].add_patch(Rectangle((0.2, 0.1), 0.6, 0.8 * flow_level,
                                                     facecolor='blue', alpha=0.5))
        self.axes['flow_diagram'].text(0.5, 0.05, f"{status['coolant_flow_rate']:.0f}%",
                                      ha='center', fontweight='bold')

        plt.tight_layout()

    def start_monitoring(self):
        """Start the real-time monitoring dashboard"""
        self.create_dashboard()

        # Create animation
        ani = animation.FuncAnimation(self.fig, self.update_dashboard,
                                    interval=100, blit=False)

        plt.show()
        return ani


class SafetyAnalyzer:
    """Advanced safety analysis and prediction system"""

    def __init__(self, reactor: NuclearReactor):
        self.reactor = reactor
        self.prediction_horizon = 100  # Time steps to predict ahead

    def predict_parameter_trajectory(self, parameter: str, steps_ahead: int = 100) -> List[float]:
        """Predict future parameter values based on current trends"""
        history = self.reactor.history

        if len(history['time']) < 10:
            return []

        # Get recent values
        recent_values = history[parameter][-50:] if len(history[parameter]) > 50 else history[parameter]

        if len(recent_values) < 2:
            return []

        # Simple linear extrapolation (could use more sophisticated methods)
        x = np.arange(len(recent_values))
        coeffs = np.polyfit(x, recent_values, min(2, len(recent_values) - 1))
        poly = np.poly1d(coeffs)

        # Predict future values
        future_x = np.arange(len(recent_values), len(recent_values) + steps_ahead)
        predictions = poly(future_x)

        return predictions.tolist()

    def calculate_time_to_limit(self, parameter: str, limit: float) -> float:
        """Calculate time until parameter reaches safety limit"""
        predictions = self.predict_parameter_trajectory(parameter)

        if not predictions:
            return float('inf')

        current_value = self.reactor.get_status()[parameter]

        # Check if we're moving toward or away from limit
        if abs(predictions[-1] - limit) > abs(current_value - limit):
            return float('inf')  # Moving away from limit

        # Find when limit is crossed
        for i, pred_value in enumerate(predictions):
            if (current_value < limit and pred_value >= limit) or \
               (current_value > limit and pred_value <= limit):
                return i * self.reactor.dt

        return float('inf')

    def generate_safety_recommendations(self) -> List[str]:
        """Generate safety recommendations based on current state"""
        status = self.reactor.get_status()
        recommendations = []

        # Temperature recommendations
        if status['core_temp'] > 310:
            recommendations.append(f"Reduce reactor power to lower core temperature")
            recommendations.append(f"Increase coolant flow rate to improve heat removal")

        # Pressure recommendations
        if status['primary_pressure'] > 150:
            if status['core_temp'] > 310:
                recommendations.append(f"Temperature-driven pressure rise - focus on cooling")
            else:
                recommendations.append(f"Check pressurizer spray valves")

        # Power recommendations
        if status['thermal_power'] > 2900:
            recommendations.append(f"Insert control rods by 2-3% to reduce power")
            recommendations.append(f"Increase boron concentration by 10 ppm")

        # Reactivity recommendations
        if status['reactivity'] > 300:
            recommendations.append(f"URGENT: Insert control rods immediately")
            recommendations.append(f"Prepare for possible manual SCRAM")

        # Flow recommendations
        if status['coolant_flow_rate'] < 75:
            recommendations.append(f"Verify all reactor coolant pumps operational")
            recommendations.append(f"Check for flow restrictions or blockages")

        return recommendations


def run_safety_demo():
    """Demonstrate safety monitoring system"""
    print("\n" + "🛡️" * 30)
    print("   REACTOR SAFETY MONITORING SYSTEM DEMO")
    print("🛡️" * 30)

    # Create reactor and monitoring system
    reactor = NuclearReactor()
    monitor = SafetyMonitorDashboard(reactor)
    analyzer = SafetyAnalyzer(reactor)

    # Start reactor
    print("\n Starting reactor for safety demonstration...")
    reactor.perform_startup_sequence()

    # Create some challenging conditions
    print("\n Creating test conditions...")
    reactor.thermal_power = 2800  # High power
    reactor.core_temp = 310  # Elevated temperature
    reactor.control_rod_position = 20  # Rods mostly withdrawn

    # Run safety analysis
    print("\n" + "=" * 50)
    print(" SAFETY ANALYSIS REPORT")
    print("=" * 50)

    safety_report = monitor.check_safety_conditions()
    print(f"\n Overall Status: {safety_report['overall_status']}")

    print("\n Parameter Status:")
    for param, details in safety_report['parameters'].items():
        print(f"  {param:15} : {details['value']:8.1f} {details['unit']:5} - {details['status'].upper()}")

    if safety_report['actions_required']:
        print("\n Required Actions:")
        for action in safety_report['actions_required']:
            print(f"  • {action}")

    # Get recommendations
    recommendations = analyzer.generate_safety_recommendations()
    if recommendations:
        print("\n Safety Recommendations:")
        for rec in recommendations:
            print(f"  ✓ {rec}")

    # Predict time to limits
    print("\n Time to Safety Limits:")
    critical_params = [
        ('core_temp', 325.0),
        ('primary_pressure', 160.0),
        ('thermal_power', 3300.0)
    ]

    for param, limit in critical_params:
        time_to_limit = analyzer.calculate_time_to_limit(param, limit)
        if time_to_limit < float('inf'):
            print(f"  {param}: {time_to_limit:.1f} seconds to limit")
        else:
            print(f"  {param}: Not approaching limit")

    # Start monitoring dashboard
    print("\n Launching real-time monitoring dashboard...")
    print(" (Close the window to end monitoring)")
    monitor.start_monitoring()


if __name__ == "__main__":
    run_safety_demo()