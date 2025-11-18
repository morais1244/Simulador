"""
Debug script to understand how orders are distributed and processed.
"""

import json
from models.location import Location
from models.order import Order
from models.vehicle import Vehicle
from models.arc import Arc
from models.policy import Policy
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
        print(f"Pedido {order.order_id} adicionado à fila de carga de {order.origin}")

    # Create Vehicle instances
    fleet = []
    for vehicle_data in data['fleet']:
        fleet.append(Vehicle(
            vehicle_id=vehicle_data['vehicle_id'],
            capacity=vehicle_data['capacity'],
            start_location=vehicle_data['start_location']
        ))

    return locations, arcs, orders, fleet

def debug_simulation():
    """Debug the simulation to understand the flow."""

    print("Debug da Simulação")
    print("=" * 40)

    # Load and distribute data
    locations, arcs, orders, fleet = load_and_distribute_orders("simulation_inputs.json")

    print(f"\nResumo dos Dados:")
    print(f"  Localizações: {list(locations.keys())}")
    print(f"  Pedidos: {len(orders)}")
    print(f"  Veículos: {len(fleet)}")
    print(f"  Conexões: {len(arcs)}")

    # Show order distribution
    print(f"\nDistribuição de Pedidos por Localização:")
    for loc_id, location in locations.items():
        print(f"  {loc_id}: {len(location.load_queue)} pedidos na fila de carga")
        for order in location.load_queue:
            print(f"    - {order.order_id}: {order.origin} → {order.destination} (prazo: {order.due_time})")

    # Show vehicle initial positions
    print(f"\nPosições Iniciais dos Veículos:")
    for vehicle in fleet:
        print(f"  {vehicle.vehicle_id}: {vehicle.current_location} (capacidade: {vehicle.capacity})")

    # Test policy
    print(f"\nTestando Política Inteligente:")
    policy = IntelligentPolicy(locations, fleet, arcs)

    # Show distance matrix
    print(f"\nMatriz de Distâncias:")
    distance_matrix = policy.distance_matrix
    locations_list = list(locations.keys())

    # Print header
    print("     ", end="")
    for loc in locations_list:
        print(f"{loc:>6}", end="")
    print()

    # Print matrix
    for from_loc in locations_list:
        print(f"{from_loc:>4} ", end="")
        for to_loc in locations_list:
            distance = distance_matrix[from_loc][to_loc]
            if distance == float('inf'):
                print("   INF", end="")
            else:
                print(f"{distance:>6}", end="")
        print()

    # Test policy decisions for each vehicle
    print(f"\nDecisões da Política (tempo 0):")
    for vehicle in fleet:
        print(f"\n  Veículo {vehicle.vehicle_id} em {vehicle.current_location}:")

        # Get available orders
        available_orders = policy._get_available_orders(vehicle.current_location, 0)
        print(f"    Pedidos disponíveis: {len(available_orders)}")
        for priority, order in available_orders:
            print(f"      - {order.order_id}: prioridade {priority:.2f}")

        # Get next location
        next_location = policy._find_best_next_location(vehicle, 0)
        print(f"    Próxima localização: {next_location}")

        # Calculate location scores
        print(f"    Pontuações das localizações:")
        for loc_id in locations:
            if loc_id != vehicle.current_location:
                score = policy._calculate_location_score(loc_id, vehicle, 0)
                print(f"      {loc_id}: {score:.2f}")

        # Debug current location score
        current_score = policy._calculate_location_score(vehicle.current_location, vehicle, 0)
        print(f"      {vehicle.current_location} (atual): {current_score:.2f}")

if __name__ == "__main__":
    debug_simulation()
