from pathlib import Path

target = Path("/workspace/click/src/click/core.py")
content = target.read_text(encoding="utf-8")
snippet = '\n    # --- Homeostatic & Frequency Task Factory Extension: 03 ---\n    def evaluate_valence_shift(\n        self, base_state: float, deltas: list[float], length: int\n    ) -> float:\n        denom = length if length > 0 else 1\n        shifted = float(base_state) + (sum(float(d) for d in deltas) / float(denom))\n        clamped = max(0.0, min(100.0, shifted))\n        return round(clamped, 4)\n'
if snippet.strip() not in content:
    target.write_text(content + snippet, encoding="utf-8")
