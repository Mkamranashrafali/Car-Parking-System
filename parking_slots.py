import heapq

class ParkingLot:
    def __init__(self, capacity):
        self.capacity = capacity
        self.available_slots = list(range(1, capacity + 1))
        heapq.heapify(self.available_slots)
        self.occupied = set()

    def reserve_slot(self):
        while self.available_slots and self.available_slots[0] in self.occupied:
            heapq.heappop(self.available_slots)
        
        if not self.available_slots:
            return None
        
        slot = heapq.heappop(self.available_slots)
        self.occupied.add(slot)
        return slot

    def release_slot(self, slot_number):
        if slot_number < 1 or slot_number > self.capacity:
            return False
        if slot_number not in self.occupied:
            return False
        self.occupied.remove(slot_number)
        heapq.heappush(self.available_slots, slot_number)
        return True

    def get_used_slots(self):
        return sorted(list(self.occupied))

    def count_available(self):
        return self.capacity - len(self.occupied)

    def count_used(self):
        return len(self.occupied)

    def is_full(self):
        return len(self.occupied) >= self.capacity

    def report(self):
        return {
            'total_capacity': self.capacity,
            'used_slots': self.count_used(),
            'available_slots': self.count_available(),
            'utilization_percent': (self.count_used() / self.capacity) * 100
        }
