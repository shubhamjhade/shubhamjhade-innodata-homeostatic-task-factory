
    # --- Homeostatic & Frequency Task Factory Extension: 03 ---
    def evaluate_valence_shift(
        self, base_state: float, deltas: list[float], length: int
    ) -> float:
        denom = length if length > 0 else 1
        shifted = float(base_state) + (sum(float(d) for d in deltas) / float(denom))
        clamped = max(0.0, min(100.0, shifted))
        return round(clamped, 4)
