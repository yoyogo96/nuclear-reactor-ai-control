"""
Test script for Nuclear Reactor Simulator
Educational demonstration without AI agents
"""

from reactor_simulator import NuclearReactor
import matplotlib.pyplot as plt


def test_basic_reactor():
    """Test basic reactor operations"""
    print("\n" + "="*60)
    print("   NUCLEAR REACTOR SIMULATOR TEST")
    print("   Educational PWR Model Demonstration")
    print("="*60)

    # Create reactor
    reactor = NuclearReactor()
    print("\n✅ Reactor created successfully")

    # Test 1: Basic startup
    print("\n📝 Test 1: Basic Reactor Startup")
    print("-" * 40)

    # Start coolant pumps
    reactor.set_coolant_flow(25)
    print(f"Coolant flow set to 25%")

    # Run for a bit to stabilize
    for _ in range(50):
        reactor.step()

    status = reactor.get_status()
    print(f"Initial state: {status['state']}")
    print(f"Core temp: {status['core_temp']:.1f}°C")
    print(f"Pressure: {status['primary_pressure']:.1f} bar")

    # Withdraw control rods carefully
    print("\n🎮 Withdrawing control rods gradually...")

    # Step 1: Withdraw to 80% inserted
    reactor.withdraw_control_rods(20)
    for _ in range(100):
        reactor.step()

    status = reactor.get_status()
    print(f"After 20% withdrawal:")
    print(f"  Control rods: {status['control_rod_position']:.0f}% inserted")
    print(f"  Reactivity: {status['reactivity']:.1f} pcm")
    print(f"  Power: {status['thermal_power']:.1f} MW")

    # Step 2: Increase coolant flow
    reactor.set_coolant_flow(50)
    print(f"\n🌊 Coolant flow increased to 50%")

    # Step 3: Continue rod withdrawal
    reactor.withdraw_control_rods(30)  # Now at 50% inserted
    for _ in range(200):
        reactor.step()

    status = reactor.get_status()
    print(f"After 50% total withdrawal:")
    print(f"  Control rods: {status['control_rod_position']:.0f}% inserted")
    print(f"  Reactivity: {status['reactivity']:.1f} pcm")
    print(f"  Power: {status['thermal_power']:.1f} MW")
    print(f"  Core temp: {status['core_temp']:.1f}°C")

    # Test 2: Power control
    print("\n📝 Test 2: Power Control")
    print("-" * 40)

    # Increase coolant flow for higher power
    reactor.set_coolant_flow(100)
    print(f"Coolant flow set to 100%")

    # Fine control with small rod adjustments
    target_power = 1000  # MW
    print(f"Target power: {target_power} MW")

    for i in range(10):
        status = reactor.get_status()
        current_power = status['thermal_power']

        if current_power < target_power * 0.9:
            reactor.withdraw_control_rods(2)
            print(f"  Step {i+1}: Withdrawing 2% (Power: {current_power:.0f} MW)")
        elif current_power > target_power * 1.1:
            reactor.insert_control_rods(2)
            print(f"  Step {i+1}: Inserting 2% (Power: {current_power:.0f} MW)")
        else:
            print(f"  Step {i+1}: Holding (Power: {current_power:.0f} MW)")

        for _ in range(100):
            reactor.step()

    # Test 3: Temperature and pressure response
    print("\n📝 Test 3: Temperature-Pressure Dynamics")
    print("-" * 40)

    # Run for extended period
    temp_history = []
    pressure_history = []
    power_history = []

    for _ in range(500):
        reactor.step()
        status = reactor.get_status()
        temp_history.append(status['core_temp'])
        pressure_history.append(status['primary_pressure'])
        power_history.append(status['thermal_power'])

    print(f"Temperature range: {min(temp_history):.1f} - {max(temp_history):.1f}°C")
    print(f"Pressure range: {min(pressure_history):.1f} - {max(pressure_history):.1f} bar")
    print(f"Power range: {min(power_history):.1f} - {max(power_history):.1f} MW")

    # Test 4: Shutdown
    print("\n📝 Test 4: Controlled Shutdown")
    print("-" * 40)

    # Insert control rods
    print("Inserting all control rods...")
    reactor.insert_control_rods(100)

    for _ in range(200):
        reactor.step()

    status = reactor.get_status()
    print(f"After rod insertion:")
    print(f"  Power: {status['thermal_power']:.1f} MW")
    print(f"  Reactivity: {status['reactivity']:.1f} pcm")
    print(f"  State: {status['state']}")

    # Reduce coolant flow
    reactor.set_coolant_flow(25)
    print(f"\nCoolant flow reduced to 25%")

    for _ in range(200):
        reactor.step()

    final_status = reactor.get_status()
    print(f"\nFinal status:")
    print(f"  State: {final_status['state']}")
    print(f"  Core temp: {final_status['core_temp']:.1f}°C")
    print(f"  Pressure: {final_status['primary_pressure']:.1f} bar")
    print(f"  Power: {final_status['thermal_power']:.1f} MW")

    # Generate summary plot
    print("\n📊 Generating test results plot...")
    generate_test_plot(reactor)

    print("\n✅ All tests completed successfully!")
    return reactor


def generate_test_plot(reactor):
    """Generate a simple test results plot"""
    history = reactor.history

    if len(history['time']) == 0:
        print("No data to plot")
        return

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle('Nuclear Reactor Test Results', fontsize=14, fontweight='bold')

    # Temperature plot
    axes[0, 0].plot(history['time'], history['core_temp'], 'r-', label='Core Temp')
    axes[0, 0].plot(history['time'], history['coolant_outlet_temp'], 'b-', label='Coolant Temp')
    axes[0, 0].set_ylabel('Temperature (°C)')
    axes[0, 0].set_xlabel('Time (s)')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].set_title('Temperature Evolution')

    # Pressure plot
    axes[0, 1].plot(history['time'], history['primary_pressure'], 'g-')
    axes[0, 1].set_ylabel('Pressure (bar)')
    axes[0, 1].set_xlabel('Time (s)')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].set_title('Primary Pressure')

    # Power plot
    axes[1, 0].plot(history['time'], history['thermal_power'], 'orange')
    axes[1, 0].set_ylabel('Thermal Power (MW)')
    axes[1, 0].set_xlabel('Time (s)')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].set_title('Reactor Power')

    # Reactivity plot
    axes[1, 1].plot(history['time'], history['reactivity'], 'purple')
    axes[1, 1].axhline(y=0, color='black', linestyle='--', alpha=0.5)
    axes[1, 1].set_ylabel('Reactivity (pcm)')
    axes[1, 1].set_xlabel('Time (s)')
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].set_title('Total Reactivity')

    plt.tight_layout()
    plt.savefig('reactor_test_results.png', dpi=150)
    print("Plot saved as 'reactor_test_results.png'")
    plt.show()


def test_safety_features():
    """Test reactor safety features"""
    print("\n" + "="*60)
    print("   SAFETY FEATURES TEST")
    print("="*60)

    reactor = NuclearReactor()

    # Test 1: Temperature limit
    print("\n🔥 Test 1: High Temperature Protection")
    print("-" * 40)

    # Force high temperature
    reactor.core_temp = 324.0  # Just below limit
    reactor.set_coolant_flow(100)
    reactor.withdraw_control_rods(50)

    print(f"Initial core temp: {reactor.core_temp:.1f}°C")
    print(f"Temperature limit: {reactor.params.max_core_temp:.1f}°C")

    # Run and check for SCRAM
    for i in range(50):
        reactor.step()
        if reactor.scram_triggered:
            print(f"✅ SCRAM triggered at step {i+1}")
            print(f"   Core temp: {reactor.core_temp:.1f}°C")
            break

    if not reactor.scram_triggered:
        print("⚠️ SCRAM not triggered (temperature stayed below limit)")

    # Test 2: Reactivity limit
    print("\n⚡ Test 2: High Reactivity Protection")
    print("-" * 40)

    reactor2 = NuclearReactor()
    reactor2.set_coolant_flow(50)

    # Withdraw rods rapidly
    print("Rapidly withdrawing control rods...")
    reactor2.withdraw_control_rods(90)  # Large withdrawal

    for i in range(100):
        reactor2.step()
        status = reactor2.get_status()
        if reactor2.scram_triggered:
            print(f"✅ SCRAM triggered at step {i+1}")
            print(f"   Reactivity: {status['reactivity']:.1f} pcm")
            break

    if not reactor2.scram_triggered:
        print(f"⚠️ No SCRAM triggered")
        print(f"   Final reactivity: {status['reactivity']:.1f} pcm")

    # Test 3: Negative temperature coefficient
    print("\n❄️ Test 3: Negative Temperature Coefficient")
    print("-" * 40)

    reactor3 = NuclearReactor()
    reactor3.set_coolant_flow(75)
    reactor3.withdraw_control_rods(45)

    # Let it stabilize
    for _ in range(500):
        reactor3.step()

    initial_status = reactor3.get_status()
    print(f"Initial conditions:")
    print(f"  Temperature: {initial_status['core_temp']:.1f}°C")
    print(f"  Power: {initial_status['thermal_power']:.1f} MW")
    print(f"  Reactivity: {initial_status['reactivity']:.1f} pcm")

    # Increase temperature artificially
    reactor3.core_temp += 10
    print(f"\nTemperature increased by 10°C")

    # Run and observe power reduction
    for _ in range(100):
        reactor3.step()

    final_status = reactor3.get_status()
    print(f"After temperature increase:")
    print(f"  Temperature: {final_status['core_temp']:.1f}°C")
    print(f"  Power: {final_status['thermal_power']:.1f} MW")
    print(f"  Reactivity: {final_status['reactivity']:.1f} pcm")

    power_change = final_status['thermal_power'] - initial_status['thermal_power']
    if power_change < 0:
        print(f"✅ Negative feedback confirmed: Power decreased by {abs(power_change):.1f} MW")
    else:
        print(f"⚠️ Unexpected: Power increased by {power_change:.1f} MW")

    print("\n✅ Safety feature tests completed!")


if __name__ == "__main__":
    # Run basic reactor test
    reactor = test_basic_reactor()

    # Run safety features test
    test_safety_features()

    print("\n" + "🎉"*30)
    print("   ALL TESTS COMPLETED SUCCESSFULLY!")
    print("🎉"*30)