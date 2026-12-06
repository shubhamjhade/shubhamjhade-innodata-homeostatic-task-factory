

# --- Homeostatic & Frequency Task Factory Extension: 02 ---
class ClampedFrequencyParam(ParamType):
    name = "frequency"

    def __init__(
        self, min_val: float = 0.0, max_val: float = 100.0, neutral: float = 50.0
    ) -> None:
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.neutral = float(neutral)

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> float:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            num = float(value)
        else:
            try:
                num = float(str(value).strip())
            except ValueError:
                self.fail(f"{value!r} is not a valid frequency number.", param, ctx)
        return max(self.min_val, min(self.max_val, num))

    def classify_band(self, value: float) -> str:
        clamped = self.convert(value, None, None)
        if clamped <= 20.0:
            return "CRITICAL"
        if clamped <= 40.0:
            return "LOW"
        if clamped <= 60.0:
            return "NEUTRAL"
        if clamped <= 80.0:
            return "HIGH"
        return "PEAK"
