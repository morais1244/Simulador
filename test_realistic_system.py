
import json
from models.location import Location
from models.order import Order
from models.vehicle import Vehicle
from models.arc import Arc
from models.policy import Policy
from models.intelligent_policy import IntelligentPolicy
from simulator.realistic_simulator import RealisticSimulator


def load_simulation_data(json_file_path):
    """Load simulation data from JSON file."""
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

    # Create Order instances (don't distribute yet - simulator will do it)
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

    # Create Vehicle instances
    fleet = []
    for vehicle_data in data['fleet']:
        fleet.append(Vehicle(
            vehicle_id=vehicle_data['vehicle_id'],
            capacity=vehicle_data['capacity'],
            start_location=vehicle_data['start_location']
        ))

    return locations, arcs, orders, fleet


def print_detailed_results(policy_name, results):
    """Print detailed results in a formatted way."""
    print(f"\n{policy_name}:")
    print(f"  Pedidos entregues no prazo: {results['served_on_time']}")
    print(f"  Pedidos entregues com atraso: {results['served_late']}")
    print(f"  Pedidos não entregues: {results['orders_not_delivered']}")
    print(f"  Total de minutos de atraso: {results['total_late_minutes']}")
    print(f"  Distância total percorrida: {results['total_distance_traveled']}")
    print(f"  Tempo de simulação: {results['simulation_time']}")
    print(f"  Eficiência da frota: {results['fleet_efficiency']:.2f}")
    print(f"  Utilização média de capacidade: {results['avg_capacity_utilization']:.2%}")
    print(f"  Eficiência de rota: {results['route_efficiency']:.4f}")
    print(f"  Tempo médio de entrega: {results['avg_delivery_time']:.1f}")
    print(f"  Taxa de entrega no prazo: {results['on_time_delivery_rate']:.2%}")


def print_route_analysis(policy_name, results):
    """Print vehicle route analysis."""
    print(f"\nRotas dos Veículos ({policy_name}):")
    for vehicle_id, route in results['vehicle_routes'].items():
        route_str = ' → '.join(route)
        print(f"  {vehicle_id}: {route_str}")

    print(f"\nEntregas Realizadas ({policy_name}):")
    if results['order_delivery_times']:
        for order_id, delivery_time in results['order_delivery_times'].items():
            print(f"  {order_id}: entregue no tempo {delivery_time}")
    else:
        print("  Nenhuma entrega realizada")


def compare_policies():
    """Run comprehensive comparison between policies."""

    print("Comparação Completa - Sistema Realista de Roteamento")
    print("=" * 70)

    # Load data
    locations, arcs, orders, fleet = load_simulation_data("simulation_inputs.json")

    print(f"\nResumo do Cenário:")
    print(f"  Localizações: {list(locations.keys())}")
    print(f"  Pedidos: {len(orders)}")
    print(f"  Veículos: {len(fleet)}")
    print(f"  Conexões: {len(arcs)}")

    print(f"\nDetalhes dos Pedidos:")
    for order in orders:
        print(f"  {order.order_id}: {order.origin} → {order.destination}")
        print(f"    Liberação: t={order.release_time}, Prazo: t={order.due_time}, Unidades: {order.units}")

    # Test 1: Original Random Policy
    print(f"\n" + "="*50)
    print(f"TESTE 1: POLÍTICA ORIGINAL (ALEATÓRIA)")
    print(f"="*50)

    # Create fresh instances for original policy test
    locations1, arcs1, orders1, fleet1 = load_simulation_data("simulation_inputs.json")
    original_policy = Policy(locations1, fleet1)
    original_simulator = RealisticSimulator(locations1, arcs1, orders1, fleet1)
    original_results = original_simulator.run(original_policy)

    print_detailed_results("Política Original (Aleatória)", original_results)
    print_route_analysis("Política Original", original_results)

    # Test 2: Intelligent Policy
    print(f"\n" + "="*50)
    print(f"TESTE 2: POLÍTICA INTELIGENTE")
    print(f"="*50)

    # Create fresh instances for intelligent policy test
    locations2, arcs2, orders2, fleet2 = load_simulation_data("simulation_inputs.json")
    intelligent_policy = IntelligentPolicy(locations2, fleet2, arcs2)
    intelligent_simulator = RealisticSimulator(locations2, arcs2, orders2, fleet2)
    intelligent_results = intelligent_simulator.run(intelligent_policy)

    print_detailed_results("Política Inteligente", intelligent_results)
    print_route_analysis("Política Inteligente", intelligent_results)

    # Comparison Analysis
    print(f"\n" + "="*50)
    print(f"ANÁLISE COMPARATIVA")
    print(f"="*50)

    def compare_metric(metric_name, original_val, intelligent_val, higher_is_better=True, format_str="{:.2f}"):
        """Compare a single metric between policies."""
        if original_val == 0 and intelligent_val == 0:
            print(f"  {metric_name}: Ambas as políticas: {format_str.format(original_val)}")
        elif original_val == 0:
            print(f"  {metric_name}: Original: {format_str.format(original_val)}, Inteligente: {format_str.format(intelligent_val)} (melhoria infinita)")
        elif intelligent_val == 0:
            print(f"  {metric_name}: Original: {format_str.format(original_val)}, Inteligente: {format_str.format(intelligent_val)} (redução total)")
        else:
            difference = intelligent_val - original_val
            percent_change = (difference / original_val) * 100

            if higher_is_better:
                trend = "AUMENTO" if difference > 0 else "REDUÇÃO" if difference < 0 else "INALTERADO"
                improvement_word = "melhoria" if difference > 0 else "redução" if difference < 0 else "inalterado"
            else:
                trend = "REDUÇÃO" if difference > 0 else "AUMENTO" if difference < 0 else "INALTERADO"
                improvement_word = "aumento" if difference > 0 else "redução" if difference < 0 else "inalterado"

            print(f"  {metric_name}: {trend}")
            print(f"    Original: {format_str.format(original_val)}")
            print(f"    Inteligente: {format_str.format(intelligent_val)}")
            print(f"    {improvement_word.capitalize()}: {percent_change:+.1f}%")

    # Compare key metrics
    compare_metric("Pedidos entregues no prazo", original_results['served_on_time'], intelligent_results['served_on_time'], True, "{:.0f}")
    compare_metric("Distância total percorrida", original_results['total_distance_traveled'], intelligent_results['total_distance_traveled'], False, "{:.0f}")
    compare_metric("Tempo de simulação", original_results['simulation_time'], intelligent_results['simulation_time'], False, "{:.0f}")
    compare_metric("Taxa de entrega no prazo", original_results['on_time_delivery_rate'], intelligent_results['on_time_delivery_rate'], True, "{:.2%}")
    compare_metric("Eficiência de rota", original_results['route_efficiency'], intelligent_results['route_efficiency'], True, "{:.4f}")
    compare_metric("Utilização de capacidade", original_results['avg_capacity_utilization'], intelligent_results['avg_capacity_utilization'], True, "{:.2%}")

    # Summary
    print(f"\nRESUMO:")
    if intelligent_results['served_on_time'] > original_results['served_on_time']:
        print(f"  A Política Inteligente entregou {intelligent_results['served_on_time'] - original_results['served_on_time']} pedidos a mais no prazo")

    if intelligent_results['total_distance_traveled'] < original_results['total_distance_traveled']:
        distance_saved = original_results['total_distance_traveled'] - intelligent_results['total_distance_traveled']
        percent_saved = (distance_saved / original_results['total_distance_traveled']) * 100
        print(f"  A Política Inteligente reduziu a distância total em {distance_saved} unidades ({percent_saved:.1f}%)")

    if intelligent_results['simulation_time'] < original_results['simulation_time']:
        time_saved = original_results['simulation_time'] - intelligent_results['simulation_time']
        print(f"  A Política Inteligente completou a simulação {time_saved} unidades de tempo mais rápido")


if __name__ == "__main__":
    compare_policies()

