
import json
from models.location import Location
from models.order import Order
from models.vehicle import Vehicle
from models.arc import Arc
from models.intelligent_policy import IntelligentPolicy
from simulator.realistic_simulator import RealisticSimulator

def load_simulation_data(json_file_path):
    """
    Load simulation data from JSON file.

    Args:
        json_file_path (str): Path to the JSON file containing simulation data

    Returns:
        tuple: (locations, arcs, orders, fleet)
    """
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

    # Create Order instances
    orders = []
    for order_data in data['orders']:
        orders.append(Order(
            order_id=order_data['order_id'],
            origin=order_data['origin'],
            destination=order_data['destination'],
            release_time=order_data['release_time'],
            due_time=order_data['due_time'],
            units=order_data['units']
        ))

    # Create Vehicle instances
    fleet = []
    for vehicle_data in data['fleet']:
        fleet.append(Vehicle(
            vehicle_id=vehicle_data['vehicle_id'],
            capacity=vehicle_data['capacity'],
            start_location=vehicle_data['start_location']
        ))

    return locations, arcs, orders, fleet

def print_detailed_results(results):
    """
    Print detailed simulation results in a formatted way.

    Args:
        results (dict): Results dictionary from the simulator
    """
    print("\n" + "=" * 60)
    print("RESULTADOS DETALHADOS DA SIMULAÇÃO")
    print("=" * 60)

    # Métricas Básicas
    print("\n📊 MÉTRICAS BÁSICAS:")
    print(f"  • Pedidos entregues no prazo: {results['served_on_time']}")
    print(f"  • Pedidos entregues com atraso: {results['served_late']}")
    print(f"  • Total de minutos de atraso: {results['total_late_minutes']}")
    print(f"  • Pedidos entregues: {results['orders_delivered']}")
    print(f"  • Pedidos não entregues: {results['orders_not_delivered']}")

    # Métricas de Performance
    print("\n🚀 MÉTRICAS DE PERFORMANCE:")
    print(f"  • Taxa de entrega no prazo: {results['on_time_delivery_rate']:.2%}")
    print(f"  • Tempo médio de entrega: {results['avg_delivery_time']:.1f} minutos")
    print(f"  • Utilização média de capacidade: {results['avg_capacity_utilization']:.2%}")

    # Métricas de Eficiência
    print("\n⚡ MÉTRICAS DE EFICIÊNCIA:")
    print(f"  • Distância total percorrida: {results['total_distance_traveled']} unidades")
    print(f"  • Eficiência da frota: {results['fleet_efficiency']:.2f}")
    print(f"  • Eficiência de rotas: {results['route_efficiency']:.4f}")

    # Informações Temporais
    print("\n⏰ INFORMAÇÕES TEMPORAIS:")
    print(f"  • Tempo de simulação: {results['simulation_time']} minutos")

    # Rotas dos Veículos
    print("\n🚛 ROTAS DOS VEÍCULOS:")
    for vehicle_id, route in results['vehicle_routes'].items():
        route_str = " → ".join(route)
        print(f"  • {vehicle_id}: {route_str}")

    # Tempos de Entrega
    if results['order_delivery_times']:
        print("\n📦 TEMPOS DE ENTREGA DOS PEDIDOS:")
        for order_id, delivery_time in results['order_delivery_times'].items():
            print(f"  • Pedido {order_id}: entregue em {delivery_time} minutos")

def main():
    """
    Main function that demonstrates the realistic simulation system with intelligent policy.

    Loads logistics data from JSON file and runs a simulation using the realistic simulator
    with the intelligent policy for optimized routing decisions.
    """
    print("🚀 SISTEMA DE SIMULAÇÃO LOGÍSTICA")
    print("   Simulador Realista + Política Inteligente")
    print("=" * 50)

    # Load simulation data from JSON
    json_file_path = "simulation_inputs.json"
    try:
        locations, arcs, orders, fleet = load_simulation_data(json_file_path)
        print(f"✅ Dados carregados com sucesso do arquivo: {json_file_path}")
        print(f"   • Localizações: {len(locations)}")
        print(f"   • Arcos/Conexões: {len(arcs)}")
        print(f"   • Pedidos: {len(orders)}")
        print(f"   • Veículos: {len(fleet)}")

    except FileNotFoundError:
        print(f"❌ Erro: Arquivo {json_file_path} não encontrado!")
        return
    except json.JSONDecodeError:
        print(f"❌ Erro: Arquivo {json_file_path} não é um JSON válido!")
        return
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        return

    print("\n🧠 Inicializando Política Inteligente...")
    # Create intelligent policy with locations, fleet, and arcs
    policy = IntelligentPolicy(locations, fleet, arcs)

    print("🌍 Inicializando Simulador Realista...")
    # Create realistic simulator
    simulator = RealisticSimulator(locations, arcs, orders, fleet, horizon=480)

    print("\n🎯 Executando simulação...")
    print("-" * 50)

    # Run simulation
    results = simulator.run(policy)

    # Print detailed results
    print_detailed_results(results)

    # Summary
    total_orders = len(orders)
    success_rate = results['served_on_time'] / total_orders if total_orders > 0 else 0

    print("\n" + "=" * 60)
    print("RESUMO EXECUTIVO")
    print("=" * 60)
    print(f"Taxa de Sucesso: {success_rate:.2%}")
    print(f"Eficiência Operacional: {results['avg_capacity_utilization']:.2%}")
    print(f"Otimização de Rotas: {results['route_efficiency']:.4f} entregas/unidade de distância")

    if success_rate >= 0.9:
        print("🎉 EXCELENTE PERFORMANCE! Sistema altamente otimizado.")
    elif success_rate >= 0.7:
        print("✅ BOA PERFORMANCE! Sistema funcionando bem.")
    elif success_rate >= 0.5:
        print("⚠️  PERFORMANCE REGULAR. Há espaço para melhorias.")
    else:
        print("❌ PERFORMANCE BAIXA. Sistema precisa de otimização significativa.")

    print("\n" + "=" * 60)

    return results


if __name__ == "__main__":
    main()
