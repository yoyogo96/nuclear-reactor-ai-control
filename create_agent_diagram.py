#!/usr/bin/env python3
"""Create conceptual diagram for multi-agent system architecture"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Rectangle
import matplotlib.lines as mlines
import numpy as np

def create_agent_architecture_diagram():
    """Create comprehensive agent architecture diagram"""

    # Create figure with two subplots
    fig = plt.figure(figsize=(16, 10))

    # First subplot - Agent Hierarchy and Communication
    ax1 = fig.add_subplot(121)
    ax1.set_xlim(-0.1, 1.1)
    ax1.set_ylim(-0.1, 1.1)
    ax1.axis('off')
    ax1.set_title('Multi-Agent System Hierarchy & Communication', fontsize=14, fontweight='bold', pad=20)

    # Define colors
    color_chief = '#2E86AB'
    color_physics = '#A23B72'
    color_thermal = '#F18F01'
    color_safety = '#C73E1D'
    color_reactor = '#6A994E'

    # Chief Reactor Operator (top)
    chief_box = FancyBboxPatch((0.3, 0.75), 0.4, 0.15,
                                boxstyle="round,pad=0.02",
                                linewidth=2, edgecolor='black',
                                facecolor=color_chief, alpha=0.8)
    ax1.add_patch(chief_box)
    ax1.text(0.5, 0.825, 'Chief Reactor\nOperator Agent',
             ha='center', va='center', fontsize=11, fontweight='bold', color='white')
    ax1.text(0.5, 0.78, '• Strategy & Coordination\n• Task Delegation\n• Decision Making',
             ha='center', va='center', fontsize=8, color='white')

    # Nuclear Physics Engineer (left)
    physics_box = FancyBboxPatch((0.02, 0.45), 0.28, 0.15,
                                  boxstyle="round,pad=0.02",
                                  linewidth=2, edgecolor='black',
                                  facecolor=color_physics, alpha=0.8)
    ax1.add_patch(physics_box)
    ax1.text(0.16, 0.55, 'Nuclear Physics\nEngineer',
             ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    ax1.text(0.16, 0.49, '• Reactivity Control\n• Criticality Mgmt\n• Xenon Prediction',
             ha='center', va='center', fontsize=8, color='white')

    # Thermal Systems Operator (middle)
    thermal_box = FancyBboxPatch((0.36, 0.45), 0.28, 0.15,
                                  boxstyle="round,pad=0.02",
                                  linewidth=2, edgecolor='black',
                                  facecolor=color_thermal, alpha=0.8)
    ax1.add_patch(thermal_box)
    ax1.text(0.5, 0.55, 'Thermal Systems\nOperator',
             ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    ax1.text(0.5, 0.49, '• Temperature Control\n• Heat Removal\n• Flow Management',
             ha='center', va='center', fontsize=8, color='white')

    # Safety Systems Engineer (right)
    safety_box = FancyBboxPatch((0.7, 0.45), 0.28, 0.15,
                                 boxstyle="round,pad=0.02",
                                 linewidth=2, edgecolor='black',
                                 facecolor=color_safety, alpha=0.8)
    ax1.add_patch(safety_box)
    ax1.text(0.84, 0.55, 'Safety Systems\nEngineer',
             ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    ax1.text(0.84, 0.49, '• Limit Monitoring\n• SCRAM Logic\n• Risk Assessment',
             ha='center', va='center', fontsize=8, color='white')

    # Reactor Physics Model (bottom)
    reactor_box = FancyBboxPatch((0.25, 0.15), 0.5, 0.15,
                                  boxstyle="round,pad=0.02",
                                  linewidth=2, edgecolor='black',
                                  facecolor=color_reactor, alpha=0.8)
    ax1.add_patch(reactor_box)
    ax1.text(0.5, 0.25, 'PWR Physics Simulation',
             ha='center', va='center', fontsize=11, fontweight='bold', color='white')
    ax1.text(0.5, 0.19, '• Point Kinetics • Thermal Hydraulics • Feedback Mechanisms',
             ha='center', va='center', fontsize=8, color='white')

    # Communication arrows
    # Chief to subordinates
    ax1.arrow(0.45, 0.75, -0.23, -0.12, head_width=0.02, head_length=0.02,
              fc='black', ec='black', alpha=0.7, linewidth=1.5)
    ax1.arrow(0.5, 0.75, 0, -0.12, head_width=0.02, head_length=0.02,
              fc='black', ec='black', alpha=0.7, linewidth=1.5)
    ax1.arrow(0.55, 0.75, 0.23, -0.12, head_width=0.02, head_length=0.02,
              fc='black', ec='black', alpha=0.7, linewidth=1.5)

    # Subordinates to reactor
    ax1.arrow(0.2, 0.45, 0.15, -0.12, head_width=0.02, head_length=0.02,
              fc='gray', ec='gray', alpha=0.6, linewidth=1.2)
    ax1.arrow(0.5, 0.45, 0, -0.12, head_width=0.02, head_length=0.02,
              fc='gray', ec='gray', alpha=0.6, linewidth=1.2)
    ax1.arrow(0.8, 0.45, -0.15, -0.12, head_width=0.02, head_length=0.02,
              fc='gray', ec='gray', alpha=0.6, linewidth=1.2)

    # Bidirectional communication between agents (dashed lines)
    ax1.plot([0.3, 0.36], [0.52, 0.52], 'k--', alpha=0.4, linewidth=1)
    ax1.plot([0.64, 0.7], [0.52, 0.52], 'k--', alpha=0.4, linewidth=1)

    # Add legend for communication types
    ax1.text(0.05, 0.05, 'Control Flow', fontsize=9, fontweight='bold')
    ax1.arrow(0.02, 0.03, 0.08, 0, head_width=0.015, head_length=0.015,
              fc='black', ec='black', alpha=0.7, linewidth=1.5)

    ax1.text(0.25, 0.05, 'Data Flow', fontsize=9, fontweight='bold')
    ax1.arrow(0.22, 0.03, 0.08, 0, head_width=0.015, head_length=0.015,
              fc='gray', ec='gray', alpha=0.6, linewidth=1.2)

    ax1.text(0.43, 0.05, 'Peer Communication', fontsize=9, fontweight='bold')
    ax1.plot([0.4, 0.5], [0.03, 0.03], 'k--', alpha=0.4, linewidth=1)

    # Second subplot - Agent Decision Flow
    ax2 = fig.add_subplot(122)
    ax2.set_xlim(-0.1, 1.1)
    ax2.set_ylim(-0.1, 1.1)
    ax2.axis('off')
    ax2.set_title('Agent Decision-Making Process Flow', fontsize=14, fontweight='bold', pad=20)

    # Define process boxes
    processes = [
        (0.5, 0.9, 'Plant State\nMonitoring', '#34495e'),
        (0.5, 0.75, 'Situation\nAssessment', '#3498db'),
        (0.2, 0.6, 'Physics\nCalculation', color_physics),
        (0.5, 0.6, 'Control\nStrategy', color_chief),
        (0.8, 0.6, 'Safety\nEvaluation', color_safety),
        (0.5, 0.45, 'Action\nCoordination', '#16a085'),
        (0.5, 0.3, 'Control\nExecution', color_thermal),
        (0.5, 0.15, 'Feedback &\nLearning', '#e67e22'),
    ]

    # Draw process boxes
    for x, y, text, color in processes:
        if 'Safety' in text:
            box = FancyBboxPatch((x-0.12, y-0.05), 0.24, 0.1,
                                  boxstyle="round,pad=0.015",
                                  linewidth=2, edgecolor='red',
                                  facecolor=color, alpha=0.8)
        else:
            box = FancyBboxPatch((x-0.1, y-0.05), 0.2, 0.1,
                                  boxstyle="round,pad=0.015",
                                  linewidth=1.5, edgecolor='black',
                                  facecolor=color, alpha=0.8)
        ax2.add_patch(box)
        ax2.text(x, y, text, ha='center', va='center',
                fontsize=10, fontweight='bold', color='white')

    # Draw flow arrows
    flows = [
        (0.5, 0.85, 0.5, 0.8),    # Monitoring to Assessment
        (0.5, 0.7, 0.5, 0.65),     # Assessment to Strategy
        (0.45, 0.72, 0.25, 0.63),  # Assessment to Physics
        (0.55, 0.72, 0.75, 0.63),  # Assessment to Safety
        (0.25, 0.55, 0.45, 0.5),   # Physics to Coordination
        (0.5, 0.55, 0.5, 0.5),     # Strategy to Coordination
        (0.75, 0.55, 0.55, 0.5),   # Safety to Coordination
        (0.5, 0.4, 0.5, 0.35),     # Coordination to Execution
        (0.5, 0.25, 0.5, 0.2),     # Execution to Learning
    ]

    for x1, y1, x2, y2 in flows:
        ax2.arrow(x1, y1, x2-x1, y2-y1, head_width=0.02, head_length=0.015,
                 fc='black', ec='black', alpha=0.6, linewidth=1.2)

    # Feedback loop
    ax2.annotate('', xy=(0.45, 0.88), xytext=(0.45, 0.17),
                arrowprops=dict(arrowstyle='->', lw=1.5, color='blue', alpha=0.4,
                               connectionstyle="arc3,rad=-0.5"))

    # Add rate limit indicator
    ax2.text(0.9, 0.45, '55°C/hr\nLimit', ha='center', va='center',
            fontsize=9, fontweight='bold', color='red',
            bbox=dict(boxstyle="round,pad=0.3", facecolor='yellow', alpha=0.3))

    # Add SCRAM trigger
    ax2.text(0.9, 0.3, 'SCRAM\nTrigger', ha='center', va='center',
            fontsize=9, fontweight='bold', color='white',
            bbox=dict(boxstyle="round,pad=0.3", facecolor='red', alpha=0.8))

    # Draw connection from Safety to SCRAM
    ax2.plot([0.86, 0.86], [0.55, 0.35], 'r-', linewidth=2, alpha=0.6)
    ax2.arrow(0.86, 0.35, 0, -0.01, head_width=0.02, head_length=0.01,
             fc='red', ec='red', alpha=0.8, linewidth=2)

    # Add time scale indicator
    ax2.text(0.1, 0.95, 'Real-time Loop\n(100ms cycle)', fontsize=9,
            bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgreen', alpha=0.5))

    # Add CrewAI Framework label
    ax2.text(0.5, 0.02, 'CrewAI Framework Integration Layer',
            ha='center', va='center', fontsize=10, style='italic',
            bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgray', alpha=0.5))

    plt.tight_layout()
    plt.savefig('figures/agent_architecture.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()

    # Create second diagram - Agent Interaction During Heat-up
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')
    ax.set_title('Agent Interactions During Reactor Heat-up Operation',
                fontsize=14, fontweight='bold', pad=20)

    # Timeline
    ax.arrow(0.5, 1, 9, 0, head_width=0.1, head_length=0.1,
            fc='black', ec='black', linewidth=2)
    ax.text(9.7, 0.9, 'Time', fontsize=11, fontweight='bold')

    # Time markers
    time_points = [1, 3, 5, 7, 9]
    time_labels = ['0h', '3h', '6h', '9h', '12h']
    for tp, tl in zip(time_points, time_labels):
        ax.plot([tp, tp], [0.95, 1.05], 'k-', linewidth=1.5)
        ax.text(tp, 0.7, tl, ha='center', fontsize=10)

    # Agent lanes
    agents = [
        ('Chief Operator', 5, color_chief),
        ('Physics Engineer', 4, color_physics),
        ('Thermal Operator', 3, color_thermal),
        ('Safety Engineer', 2, color_safety)
    ]

    for name, y, color in agents:
        ax.text(0.2, y, name, fontsize=10, fontweight='bold', va='center')
        ax.plot([0.5, 9.5], [y, y], '--', color=color, alpha=0.3, linewidth=1)

    # Agent actions
    actions = [
        # (time_start, time_end, agent_y, action, color)
        (1, 1.5, 5, 'Initiate\nHeat-up', color_chief),
        (1.2, 1.8, 4, 'Calculate\nECC', color_physics),
        (1.5, 2, 3, 'Start RCP\n& Heating', color_thermal),
        (1, 9, 2, 'Monitor\nLimits', color_safety),

        (2.5, 3, 5, 'Coordinate\nPower Rise', color_chief),
        (2.7, 3.3, 4, 'Rod\nWithdrawal', color_physics),
        (3, 3.5, 3, 'Adjust\nCooling', color_thermal),

        (4, 4.5, 5, 'Check\nProgress', color_chief),
        (4.2, 4.8, 4, 'Xenon\nPrediction', color_physics),
        (4.5, 5, 3, 'Optimize\nHeat Rate', color_thermal),

        (6, 6.5, 5, 'Stabilize at\nHot Standby', color_chief),
        (6.2, 6.8, 4, 'Maintain\nCriticality', color_physics),
        (6.5, 7, 3, 'Maintain\nTemperature', color_thermal),

        (7.5, 8, 5, 'Complete\nHeat-up', color_chief),
    ]

    for t_start, t_end, y, action, color in actions:
        rect = FancyBboxPatch((t_start, y-0.15), t_end-t_start, 0.3,
                              boxstyle="round,pad=0.02",
                              linewidth=1, edgecolor='black',
                              facecolor=color, alpha=0.8)
        ax.add_patch(rect)
        ax.text((t_start+t_end)/2, y, action, ha='center', va='center',
               fontsize=8, color='white', fontweight='bold')

    # Communication arrows between agents
    comm_arrows = [
        (1.25, 5, 1.45, 4, 'ECC request'),
        (1.75, 4, 1.85, 3, 'Power available'),
        (2.75, 5, 2.95, 4, 'Rod command'),
        (3.25, 4, 3.35, 3, 'Temp feedback'),
        (4.25, 5, 4.45, 4, 'Status check'),
        (4.75, 3, 4.85, 2, 'Rate verify'),
    ]

    for x1, y1, x2, y2, label in comm_arrows:
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                   arrowprops=dict(arrowstyle='->', lw=1, color='blue', alpha=0.6))
        mid_x, mid_y = (x1+x2)/2, (y1+y2)/2
        ax.text(mid_x+0.1, mid_y, label, fontsize=7, style='italic', color='blue')

    # Temperature profile overlay
    t = np.linspace(1, 8, 100)
    temp_profile = 20 + (300-20) * (1 - np.exp(-(t-1)/3))
    temp_scaled = 1.5 + temp_profile / 100  # Scale to fit
    ax.fill_between(t, 1, temp_scaled, alpha=0.2, color='red', label='Core Temperature')
    ax.plot(t, temp_scaled, 'r-', alpha=0.5, linewidth=2)

    # Add temperature axis
    ax2_temp = ax.twinx()
    ax2_temp.set_ylim(0, 350)
    ax2_temp.set_ylabel('Core Temperature (°C)', fontsize=10)
    ax2_temp.tick_params(labelsize=9)

    # Add legend
    ax.text(8.5, 5.5, 'Temperature Profile', fontsize=9, color='red')
    ax.text(0.5, 5.7, 'Agent Activity', fontsize=9,
           bbox=dict(boxstyle="round,pad=0.2", facecolor='lightblue', alpha=0.5))
    ax.text(0.5, 5.4, 'Communication', fontsize=9, color='blue', style='italic')

    # Rate limit line
    ax.axhline(y=5.8, color='red', linestyle='--', alpha=0.5, linewidth=2)
    ax.text(5, 5.9, '55°C/hr Rate Limit', ha='center', fontsize=9,
           color='red', fontweight='bold')

    plt.tight_layout()
    plt.savefig('figures/agent_interaction.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()

    print("Agent architecture diagrams created successfully!")
    return 'figures/agent_architecture.png', 'figures/agent_interaction.png'

if __name__ == "__main__":
    diagram1, diagram2 = create_agent_architecture_diagram()
    print(f"✓ Created: {diagram1}")
    print(f"✓ Created: {diagram2}")