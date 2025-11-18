#!/usr/bin/env python3
"""
Script simples para executar a simulação com o simulador realista e política inteligente.

Este script oferece uma interface simplificada para rodar diferentes configurações
da simulação logística.
"""

import json
import sys
import argparse
from models.location import Location
from models.order import Order
from models.vehicle import Vehicle
from models.arc import Arc
from models.intelligent_policy import IntelligentPolicy
from models.policy import Policy
from simulator.realistic_simulator import RealisticSimulator
from simulator.simulator import Simulator


def load_simulation_data(json_file_path):
    """Carrega dados de simulação do arquivo JSON."""
    with open(json_file_path, 'r') as file:
        data = json.load(file)

    # Criar instâncias de Location
    locations = {}
    for loc_id, loc_data in data['locations'].items():
        locations[loc_id] = Location(
            location_id=loc_data['location_id'],
            base_load=loc_data['base_load'],
            gamma=loc_data['gamma'],
            base_unload=loc_data['base_unload'],
            delta=loc_data['delta']
        )

    # Criar instâncias de Arc
    arcs = []
    for arc_data in data['arcs']:
        arcs.append(Arc(
            from_location=arc_data['from_location'],
            to_location=arc_data['to_location'],
            transit_time=arc_data['transit_time']
        ))

    # Criar instâncias de Order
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

    # Criar instâncias de Vehicle
    fleet = []
    for vehicle_data in data['fleet']:
        fleet.append(Vehicle(
            vehicle_id=vehicle_data['vehicle_id'],
            capacity=vehicle_data['capacity'],
            start_location=vehicle_data['start_location']
        ))

    return locations, arcs, orders, fleet


def run_simulation(simulator_type='realistic', policy_type='intelligent', data_file='simulation_inputs.json', horizon=480):
    """
    Executa a simulação com os parâmetros especificados.

    Args:
        simulator_type (str): 'realistic' ou 'basic'
        policy_type (str): 'intelligent' ou 'basic'
        data_file (str): Caminho para o arquivo de dados JSON
        horizon (int): Horizonte de tempo da simulação
    """

    print(f"🚀 EXECUTANDO SIMULAÇÃO LOGÍSTICA")
    print(f"   Simulador: {simulator_type.upper()}")
    print(f"   Política: {policy_type.upper()}")
    print(f"   Dados: {data_file}")
    print(f"   Horizonte: {horizon} minutos")
    print("=" * 50)

    try:
        # Carregar dados
        locations, arcs, orders, fleet = load_simulation_data(data_file)
        print(f"✅ Dados carregados: {len(locations)} locais, {len(orders)} pedidos, {len(fleet)} veículos")

        # Escolher política
        if policy_type == 'intelligent':
            policy = IntelligentPolicy(locations, fleet, arcs)
        else:
            policy = Policy(locations, fleet)

        # Escolher simulador
        if simulator_type == 'realistic':
            simulator = RealisticSimulator(locations, arcs, orders, fleet, horizon=horizon)
        else:
            simulator = Simulator(locations, arcs, orders, fleet)

        print(f"\n🎯 Iniciando simulação...")
        print("-" * 50)

        # Executar simulação
        results = simulator.run(policy)

        # Exibir resultados
        print_summary_results(results, len(orders))

        return results

    except FileNotFoundError:
        print(f"❌ Erro: Arquivo {data_file} não encontrado!")
        return None
    except Exception as e:
        print(f"❌ Erro durante a simulação: {e}")
        return None


def print_summary_results(results, total_orders):
    """Exibe um resumo dos resultados da simulação."""

    print("\n" + "=" * 50)
    print("RESUMO DOS RESULTADOS")
    print("=" * 50)

    # Métricas principais
    served_on_time = results.get('served_on_time', 0)
    served_late = results.get('served_late', 0)
    late_minutes = results.get('total_late_minutes', 0)

    success_rate = served_on_time / total_orders if total_orders > 0 else 0

    print(f"📦 ENTREGAS:")
    print(f"   • No prazo: {served_on_time}/{total_orders} ({success_rate:.1%})")
    print(f"   • Com atraso: {served_late} (total: {late_minutes} min)")

    if 'total_distance_traveled' in results:
        print(f"\n🛣️  LOGÍSTICA:")
        print(f"   • Distância total: {results['total_distance_traveled']} unidades")
        print(f"   • Eficiência: {results.get('route_efficiency', 0):.4f} entregas/distância")

        if 'avg_capacity_utilization' in results:
            print(f"   • Utilização média: {results['avg_capacity_utilization']:.1%}")

    # Avaliação de performance
    print(f"\n📊 AVALIAÇÃO:")
    if success_rate >= 0.9:
        print("   🎉 EXCELENTE! Performance superior.")
    elif success_rate >= 0.75:
        print("   ✅ MUITO BOM! Sistema eficiente.")
    elif success_rate >= 0.6:
        print("   ⚠️  REGULAR. Pode ser melhorado.")
    else:
        print("   ❌ BAIXO. Necessita otimização urgente.")

    print("=" * 50)


def main():
    """Função principal com interface de linha de comando."""

    parser = argparse.ArgumentParser(
        description='Sistema de Simulação Logística',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python run_realistic_simulation.py                           # Configuração padrão
  python run_realistic_simulation.py --policy basic           # Política básica
  python run_realistic_simulation.py --simulator basic        # Simulador básico
  python run_realistic_simulation.py --horizon 600            # Horizonte personalizado
        """
    )

    parser.add_argument(
        '--simulator', '-s',
        choices=['realistic', 'basic'],
        default='realistic',
        help='Tipo de simulador (padrão: realistic)'
    )

    parser.add_argument(
        '--policy', '-p',
        choices=['intelligent', 'basic'],
        default='intelligent',
        help='Tipo de política (padrão: intelligent)'
    )

    parser.add_argument(
        '--data', '-d',
        default='simulation_inputs.json',
        help='Arquivo de dados JSON (padrão: simulation_inputs.json)'
    )

    parser.add_argument(
        '--horizon', '-t',
        type=int,
        default=480,
        help='Horizonte de tempo em minutos (padrão: 480)'
    )

    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Modo silencioso (apenas resultados finais)'
    )

    args = parser.parse_args()

    # Executar simulação
    results = run_simulation(
        simulator_type=args.simulator,
        policy_type=args.policy,
        data_file=args.data,
        horizon=args.horizon
    )

    # Códigos de saída
    if results is None:
        sys.exit(1)

    success_rate = results.get('served_on_time', 0) / 6  # Assumindo 6 pedidos

    if success_rate >= 0.9:
        sys.exit(0)  # Sucesso total
    elif success_rate >= 0.6:
        sys.exit(2)  # Sucesso parcial
    else:
        sys.exit(3)  # Performance baixa


if __name__ == "__main__":
    main()
