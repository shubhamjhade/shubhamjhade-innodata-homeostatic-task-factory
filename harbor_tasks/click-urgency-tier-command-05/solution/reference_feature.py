
    # --- Homeostatic & Frequency Task Factory Extension: 05 ---
    def resolve_urgency_mode(self, state_value: float) -> tuple[str, str]:
        val = float(state_value)
        if val <= 20.0:
            return ("EMERGENCY", "recover")
        if val <= 40.0:
            return ("ELEVATED", "adjust")
        if val <= 75.0:
            return ("NOMINAL", "maintain")
        return ("OPTIMAL", "explore")
