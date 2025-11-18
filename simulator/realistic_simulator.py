
from collections import defaultdict
import copy


class RealisticSimulator:

    def __init__(self, locations, arcs, orders, fleet, horizon=480):

        self.locations = locations
        self.arcs = arcs
        self.orders = orders
        self.fleet = fleet
        self.horizon = horizon

        self.transit_times = self._build_transit_matrix()

        self.current_time = 0
        self.total_distance_traveled = 0                  # Contador de distância total
        self.vehicle_routes = {v.vehicle_id: [v.current_location] for v in fleet} # Dicionario de rotas de veiculos
        self.capacity_utilization_log = []                 # Lista de utilizacao de capacidade de veiculos
        self.order_delivery_times = {}                     # Dicionario de tempo de entrega de pedidos
        self.delivered_orders = set()                      # Conjunto de pedidos entregues

        self.events = []                                   # Lista de eventos

    def _build_transit_matrix(self):

        times = defaultdict(lambda: defaultdict(lambda: float('inf')))

        for loc in self.locations:
            times[loc][loc] = 0

        for arc in self.arcs:
            times[arc.from_location][arc.to_location] = arc.transit_time

        locations_list = list(self.locations.keys())
        for k in locations_list:
            for i in locations_list:
                for j in locations_list:
                    if times[i][k] + times[k][j] < times[i][j]:
                        times[i][j] = times[i][k] + times[k][j]

        return times

    def _get_transit_time(self, from_loc, to_loc):

        return self.transit_times[from_loc][to_loc]

    def _schedule_event(self, time, vehicle_id, event_type, data=None):

        self.events.append((time, vehicle_id, event_type, data))  # adiciona evento a lista de eventos
        self.events.sort()                                        # ordena por ordem de eventos

    def _distribute_orders_to_locations(self):
        """Garante que cada pedido seja entregue em sua origem."""
        # Limpa filas existentes
        for location in self.locations.values():
            location.load_queue = []

        # Distribui pedidos para suas origens
        for order in self.orders: # para cada pedido
            origin_location = self.locations[order.origin] # pega localizacao de origem do pedido
            origin_location.load_queue.append(order) # adiciona pedido a fila de carregamento da localizacao de origem

    def _log_capacity_utilization(self):
        """Registra a utilização de capacidade de todos os veículos."""
        utilization_data = {
            'time': self.current_time,
            'vehicles': {}
        }

        for vehicle in self.fleet: # para cada veiculo
            utilization = len(vehicle.load) / vehicle.capacity if vehicle.capacity > 0 else 0 # calcula utilizacao de capacidade
            utilization_data['vehicles'][vehicle.vehicle_id] = {
                'utilization': utilization,
                'load': len(vehicle.load),
                'capacity': vehicle.capacity,
                'location': vehicle.current_location
            } # adiciona dados de utilizacao de capacidade ao dicionario

        self.capacity_utilization_log.append(utilization_data)

    def _process_vehicle_actions(self, vehicle, policy):
        """Orquestrar o ciclo completo de decisão e execução para um único veículo que está disponível para agir."""
        if vehicle.available_at > self.current_time:
            return  # veiculo nao esta disponivel

        # pega acoes da politica
        unloads, loads, next_location = policy.choose_actions(vehicle, self.current_time)

        # processa entregas
        for order in unloads:                                    # entrega pedidos
            if order.order_id not in self.delivered_orders:      # se o pedido nao foi entregue
                order.delivery_time = self.current_time          # atualiza tempo de entrega
                self.order_delivery_times[order.order_id] = self.current_time # atualiza dicionario de tempo de entrega
                self.delivered_orders.add(order.order_id)                    # adiciona pedido entregue ao conjunto
                print(f"  Pedido {order.order_id} entregue no tempo {self.current_time}") # imprime mensagem de entrega

        # processa carregamentos
        for order in loads:                                        # carrega pedidos
            current_location = self.locations[vehicle.current_location] # pega localizacao atual do veiculo
            if order in current_location.load_queue:                # se o pedido esta na fila de carregamento
                current_location.load_queue.remove(order)           # remove o pedido da fila de carregamento
                print(f"  Pedido {order.order_id} carregado no veículo {vehicle.vehicle_id}") # imprime mensagem de carregamento

        operation_time = 0                                       # tempo de operacao
        if unloads:                                              # se ha pedidos para descarregar
            location = self.locations[vehicle.current_location]  # pega localizacao atual do veiculo
            total_units = sum(order.units for order in unloads)  # calcula total de unidades a descarregar
            operation_time += location.unload_time(total_units)  # atualiza tempo de operacao realista

        if loads:                                               # se ha pedidos para carregar
            location = self.locations[vehicle.current_location] # pega localizacao atual do veiculo
            total_units = sum(order.units for order in loads)   # calcula total de unidades a carregar
            operation_time += location.load_time(total_units)   # atualiza tempo de operacao realista

        # movimenta para proxima localizacao
        if next_location != vehicle.current_location:
            # calcula tempo de viagem
            transit_time = self._get_transit_time(vehicle.current_location, next_location)

            if transit_time != float('inf'):
                # registra distancia percorrida
                self.total_distance_traveled += transit_time

                # agenda chegada na proxima localizacao
                arrival_time = self.current_time + operation_time + transit_time
                self._schedule_event(arrival_time, vehicle.vehicle_id, 'arrive', next_location)

                # atualiza disponibilidade do veiculo
                vehicle.available_at = arrival_time

                print(f"  {vehicle.vehicle_id} viajando de {vehicle.current_location} para {next_location} (chegada em {arrival_time})")
            else:
                print(f"  Não é possível viajar de {vehicle.current_location} para {next_location}")
        else:
            # permanece na localizacao atual, apenas conta com tempo de operacao
            vehicle.available_at = self.current_time + operation_time

    def _process_events(self):
        """Processa todos os eventos agendados para o tempo atual."""
        current_events = [e for e in self.events if e[0] == self.current_time] # pega eventos do tempo atual
        self.events = [e for e in self.events if e[0] > self.current_time]     # remove eventos do tempo atual

        for time, vehicle_id, event_type, data in current_events: # processa eventos do tempo atual
            vehicle = next(v for v in self.fleet if v.vehicle_id == vehicle_id) # pega veiculo

            if event_type == 'arrive': # se evento for chegada
                old_location = vehicle.current_location # pega localizacao atual do veiculo
                vehicle.current_location = data         # atualiza localizacao do veiculo
                self.vehicle_routes[vehicle_id].append(data) # adiciona localizacao ao historico de rotas
                print(f"  {vehicle_id} chegou em {data} (saiu de {old_location})") # imprime mensagem de chegada

    def run(self, policy):
        """Executa a simulação com timing e tracking realistas."""
        print(f"Iniciando Simulação Realista")
        print(f"Horizonte de tempo: {self.horizon}")
        print(f"Veículos: {len(self.fleet)}")
        print(f"Pedidos: {len(self.orders)}")
        print("=" * 50)


        self.current_time = 0
        self._distribute_orders_to_locations()

        print(f"\nEstado Inicial (tempo {self.current_time}):")
        for vehicle in self.fleet:
            print(f"  {vehicle.vehicle_id}: localização {vehicle.current_location}, carga {len(vehicle.load)}/{vehicle.capacity}")

        while self.current_time < self.horizon:
            print(f"\nTempo {self.current_time}")

            # processa eventos agendados
            self._process_events()

            # processa acoes dos veiculos
            for vehicle in self.fleet:
                self._process_vehicle_actions(vehicle, policy)

            # registra utilizacao de capacidade
            self._log_capacity_utilization()

            # verifica se todos os pedidos foram entregues
            if len(self.delivered_orders) == len(self.orders):
                print(f"\n Todos os pedidos foram entregues no tempo {self.current_time}!")
                break

            self.current_time += 1

        print(f"\n Simulação finalizada no tempo {self.current_time}")
        return self._get_comprehensive_results()

    def _get_comprehensive_results(self):

        served_on_time = 0
        served_late = 0
        total_late_minutes = 0

        for order in self.orders:
            if order.order_id in self.order_delivery_times:
                delivery_time = self.order_delivery_times[order.order_id]
                if delivery_time <= order.due_time:
                    served_on_time += 1
                else:
                    served_late += 1
                    total_late_minutes += (delivery_time - order.due_time)

        total_orders = len(self.orders)
        total_vehicles = len(self.fleet)

        # eficiencia da frota
        fleet_efficiency = self.total_distance_traveled / total_vehicles if total_vehicles > 0 else 0

        total_utilization = 0
        utilization_count = 0
        for log_entry in self.capacity_utilization_log:
            for vehicle_data in log_entry['vehicles'].values():
                total_utilization += vehicle_data['utilization']
                utilization_count += 1

        avg_capacity_utilization = total_utilization / utilization_count if utilization_count > 0 else 0

        # eficiencia de rotas
        orders_delivered = len(self.delivered_orders)
        route_efficiency = orders_delivered / self.total_distance_traveled if self.total_distance_traveled > 0 else 0

        # tempo medio de entrega
        delivery_times = []
        for order in self.orders:
            if order.order_id in self.order_delivery_times:
                delivery_time = self.order_delivery_times[order.order_id] - order.release_time
                delivery_times.append(delivery_time)

        avg_delivery_time = sum(delivery_times) / len(delivery_times) if delivery_times else 0

        # taxa de entrega no prazo
        on_time_rate = served_on_time / total_orders if total_orders > 0 else 0

        return {
            # metricas basicas
            'served_on_time': served_on_time,
            'served_late': served_late,
            'total_late_minutes': total_late_minutes,
            'orders_delivered': orders_delivered,
            'orders_not_delivered': total_orders - orders_delivered,

            # metricas avançadas
            'total_distance_traveled': self.total_distance_traveled,
            'fleet_efficiency': fleet_efficiency,
            'avg_capacity_utilization': avg_capacity_utilization,
            'route_efficiency': route_efficiency,
            'avg_delivery_time': avg_delivery_time,
            'on_time_delivery_rate': on_time_rate,
            'simulation_time': self.current_time,

            # tracking detalhado
            'vehicle_routes': self.vehicle_routes,
            'capacity_utilization_log': self.capacity_utilization_log,
            'order_delivery_times': self.order_delivery_times,
            'delivered_orders': list(self.delivered_orders)
        }
