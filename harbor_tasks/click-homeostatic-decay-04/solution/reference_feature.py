
    # --- Homeostatic & Frequency Task Factory Extension: 04 ---
    def restore_homeostasis(
        self, current_state: float, target: float = 50.0, rate: float = 0.1
    ) -> float:
        next_val = float(current_state) + (float(target) - float(current_state)) * float(rate)
        return round(next_val, 4)
