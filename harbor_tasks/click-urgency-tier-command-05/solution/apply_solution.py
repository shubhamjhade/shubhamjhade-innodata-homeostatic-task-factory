from pathlib import Path

target = Path("/workspace/click/src/click/core.py")
content = target.read_text(encoding="utf-8")
snippet = '\n    # --- Homeostatic & Frequency Task Factory Extension: 05 ---\n    def resolve_urgency_mode(self, state_value: float) -> tuple[str, str]:\n        val = float(state_value)\n        if val <= 20.0:\n            return ("EMERGENCY", "recover")\n        if val <= 40.0:\n            return ("ELEVATED", "adjust")\n        if val <= 75.0:\n            return ("NOMINAL", "maintain")\n        return ("OPTIMAL", "explore")\n'
if snippet.strip() not in content:
    target.write_text(content + snippet, encoding="utf-8")
