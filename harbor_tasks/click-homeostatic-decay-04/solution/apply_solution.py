from pathlib import Path

target = Path("/workspace/click/src/click/core.py")
content = target.read_text(encoding="utf-8")
snippet = '\n    # --- Homeostatic & Frequency Task Factory Extension: 04 ---\n    def restore_homeostasis(\n        self, current_state: float, target: float = 50.0, rate: float = 0.1\n    ) -> float:\n        next_val = float(current_state) + (float(target) - float(current_state)) * float(rate)\n        return round(next_val, 4)\n'
if snippet.strip() not in content:
    target.write_text(content + snippet, encoding="utf-8")
