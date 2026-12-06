
    # --- Homeostatic & Frequency Task Factory Extension: 01 ---
    def set_homeostatic_budget(
        self, energy: float = 100.0, setpoint: float = 100.0, critical_floor: float = 20.0
    ) -> None:
        self.meta["_homeostatic_budget"] = {
            "energy": max(0.0, min(100.0, float(energy))),
            "setpoint": float(setpoint),
            "critical_floor": float(critical_floor),
        }

    def consume_budget(self, cost: float, label: str = "") -> float:
        cfg = self.meta.get("_homeostatic_budget")
        if cfg is None:
            self.set_homeostatic_budget()
            cfg = self.meta["_homeostatic_budget"]
        updated = max(0.0, min(100.0, cfg["energy"] - float(cost)))
        cfg["energy"] = updated
        if updated <= cfg["critical_floor"]:
            raise ClickException(
                f"Homeostatic critical floor reached ({updated}) during {label or 'operation'}"
            )
        return updated

    def homeostatic_deviation(self) -> float:
        cfg = self.meta.get("_homeostatic_budget")
        if cfg is None:
            return 0.0
        return abs(cfg["energy"] - cfg["setpoint"])
