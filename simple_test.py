"""
Simple test to verify the intelligent policy is working correctly.
"""

import json
from models.location import Location
from models.order import Order
from models.vehicle import Vehicle
from models.arc import Arc
from models.intelligent_policy import IntelligentPolicy
from simulator.simulator import Simulator

def load_and_distribute_orders(json_file_path):
    """Load simulation data and distribute orders to locations."""
    with open(json_file_path, 'r') as file:
        data = json.load(file)

    # Create Location instances
    locations = {}
    for loc_id, loc_data in data['locations'].items():
        locations[loc_id] = Location(
            location_id=loc_data['location_id'],
            base_load=loc_data['base_load'],
            gamma=loc_data['gamma'],
            base_unload=loc_data['base_unload'],
            delta=loc_data['delta']
        )

    # Create Arc instances
    arcs = []
    for arc_data in data['arcs']:
        arcs.append(Arc(
            from_location=arc_data['from_location'],
            to_location=arc_data['to_location'],
            transit_time=arc_data['transit_time']
        ))

    # Create Order instances and distribute to locations
    orders = []
    for order_data in data['orders']:
        order = Order(
            order_id=order_data['order_id'],
            origin=order_data['origin'],
            destination=order_data['destination'],
            release_time=order_data['release_time'],
            due_time=order_data['due_time'],
            units=order_data['units']
        )
        orders.append(order)

        # Add order to the load queue of its origin location
        origin_location = locations[order.origin]
        origin_location.load_queue.append(order)

    # Create Vehicle instances
    fleet = []
    for vehicle_data in data['fleet']:
        fleet.append(Vehicle(
            vehicle_id=vehicle_data['vehicle_id'],
            capacity=vehicle_data['capacity'],
            start_location=vehicle_data['start_location']
        ))

    return locations, arcs, orders, fleet

def test_simple_simulation():
    """Test a simple simulation with intelligent policy."""

    print("Teste Simples da Política Inteligente")
    print("=" * 50)

    # Load data
    locations, arcs, orders, fleet = load_and_distribute_orders("simulation_inputs.json")

    # Create policy and simulator
    policy = IntelligentPolicy(locations, fleet, arcs)
    simulator = Simulator(locations, arcs, orders, fleet)

    # Run simulation
    results = simulator.run(policy)

    print(f"Resultados:")
    print(f"  Pedidos entregues no prazo: {results['served_on_time']}")
    print(f"  Pedidos entregues com atraso: {results['served_late']}")
    print(f"  Total de minutos de atraso: {results['total_late_minutes']}")

    # Check final vehicle states
    print(f"\nEstado Final dos Veículos:")
    for vehicle in fleet:
        print(f"  {vehicle.vehicle_id}:")
        print(f"    Localização: {vehicle.current_location}")
        print(f"    Carga: {len(vehicle.load)}/{vehicle.capacity}")
        for order in vehicle.load:
            print(f"      - {order.order_id}: {order.origin} → {order.destination}")

    # Check order delivery times
    print(f"\nTempos de Entrega dos Pedidos:")
    for order in orders:
        if hasattr(order, 'delivery_time') and order.delivery_time > 0:
            print(f"  {order.order_id}: entregue no tempo {order.delivery_time}")
        else:
            print(f"  {order.order_id}: não entregue")

if __name__ == "__main__":
    test_simple_simulation()

