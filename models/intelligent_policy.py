from models.policy import Policy
import heapq
from collections import defaultdict

class IntelligentPolicy(Policy):

    def __init__(self, locations, fleet, arcs):

        super().__init__(locations, fleet)
        self.arcs = arcs
        self.distance_matrix = self._build_distance_matrix()        # armazena valores para apenas consulta
        self.order_priorities = {}                                  # dicionario para prioridades de pedidos

    def _build_distance_matrix(self):

        distances = defaultdict(lambda: defaultdict(lambda: float('inf'))) # dicionario de dicionarios para cada localidade

        # locais que são iguais são tempo 0
        for loc in self.locations:
            distances[loc][loc] = 0

        # Adiciona conexões diretas entre arcos e calcula a distância
        for arc in self.arcs:
            distances[arc.from_location][arc.to_location] = arc.transit_time

        # ALgoritmo para calcular menor tempo entre locais caso k intermediário verifica se usar k reduz a distância
        for k in self.locations:
            for i in self.locations:
                for j in self.locations:
                    if distances[i][k] + distances[k][j] < distances[i][j]:
                        distances[i][j] = distances[i][k] + distances[k][j]

        return distances

    def _calculate_order_priority(self, order, current_time):
        """
            Sistema calcula o tempo restante para entrega, caso for urgente ou muito urgente aumenta a prioridade,
            caso contrário foca com base no tempo restante para entrega
        """


        # calcula deadline
        time_until_deadline = order.due_time - current_time

        if time_until_deadline <= 50:  # muito urgente
            return 1000 + (50 - time_until_deadline)
        elif time_until_deadline <= 100:  # urgente
            return 500 + (100 - time_until_deadline)

        # prioridade é calculada com base no tempo restante se não for nenhum dos casos acima
        urgency_factor = max(1, 200 - time_until_deadline)

        return urgency_factor

    def _get_available_orders(self, current_location, current_time):

        available_orders = []

        for order in self.locations[current_location].load_queue:
            if order.release_time <= current_time:                      # filtra por pedidos que podem ser liberados
                priority = self._calculate_order_priority(order, current_time)  # calcula prioridade com base na função acima
                available_orders.append((priority, order))                      # adiciona na lista

        available_orders.sort(key=lambda x: x[0], reverse=True)                 # faz a ordenação com base na prioridade
        return available_orders

    def _find_best_next_location(self, vehicle, current_time):

        current_location = vehicle.current_location
        best_location = current_location
        best_score = float('-inf')

        # para cada localidade possivel, calcula o score e atualiza o melhor local
        for location_id in self.locations:
            score = self._calculate_location_score(location_id, vehicle, current_time)

            if score > best_score:
                best_score = score
                best_location = location_id

        return best_location

    def _calculate_location_score(self, location_id, vehicle, current_time):
        """
        Calcula uma pontuação para cada local possível que ele pode visitar com base nos parâmetros de prioridade 1,2,3,4
        A primeira prioridade é se o veículo tem que entregar algum pedido nessa localização - entregar é rei
        a segunda prioridade é se o local em que o veículo está tem pedidos e se ele tem capacidade de carregar esses pedidos - oportunidade local
        a terceira prioridade é se o local tem pedidos urgentes mas o veículo tem que se mover até lá - analisa de custo-beneficio
        a quarta prioridade para o veículo não ficar parado sem trabalho - penalidade contra ociosidade
        """
        score = 0
        current_location = vehicle.current_location

        # Prioridade 1
        delivery_score = 0
        for order in vehicle.load:                  # for pedido dentro da caçamba
            if order.destination == location_id:
                delivery_score += 1000  # alta prioridade para entregas

        # Prioridade 2
        loading_score = 0
        if location_id == current_location and len(vehicle.load) < vehicle.capacity: # se está no local e se tem capacidade
            available_orders = self._get_available_orders(location_id, current_time)
            if available_orders:
                # score baseado na urgência
                for priority, order in available_orders[:3]:  # considera apenas o top 3 pedidos
                    loading_score += priority
                loading_score *= 10  # amplifica

        # Prioridade 3
        movement_score = 0
        if location_id != current_location and len(vehicle.load) < vehicle.capacity: # se não está no local e se tem capacidade
            available_orders = self._get_available_orders(location_id, current_time)
            if available_orders:
                # Distancia usada
                distance = self.distance_matrix[current_location][location_id]
                if distance != float('inf'):                # se estiver definida
                    distance_factor = 100 / max(1, distance)

                    # Pedido com maior prioridade
                    best_priority = available_orders[0][0]

                    # score calculado com base na urgência/distância para locais com pedidos urgentes próximos
                    movement_score = (best_priority * distance_factor) / 10

        # Prioridade 4
        if location_id == current_location:
            available_orders = self._get_available_orders(location_id, current_time)
            if not available_orders and len(vehicle.load) == 0:
                score -= 1000  # Penalidade por ficar parado

        total_score = delivery_score + loading_score + movement_score + score     # calcula o score total
        return total_score

    def choose_actions(self, vehicle, now):

        # primeira ação, ele descarrega os pedidos na localidade atual
        unloads = vehicle.unload(self.locations[vehicle.current_location])

        # carrega os pedidos com base na prioridade
        loads = []
        available_orders = self._get_available_orders(vehicle.current_location, now)

        for priority, order in available_orders:        # for pedido dentro da lista de pedidos disponíveis
            if vehicle.load_order(order):               # se consegue carregar o pedido
                loads.append(order)
            else:
                break                                   # se estiver cheio para o loop

        # vai para a melhor localidade possível
        next_location = self._find_best_next_location(vehicle, now)

        return unloads, loads, next_location

    def get_next_location(self, current_location):

        return current_location

