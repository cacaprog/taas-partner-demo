import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[3]))

from shared.generators.dashboard_generator import DashboardGenerator
from shared.generators.errors import GateDependencyError, InputValidationError, OutputValidationError

if __name__ == "__main__":
    gen = DashboardGenerator(case_id="dp-moda-001")
    try:
        gen.validate_inputs()
        gen.check_gate_status()
        ctx = gen.build_context()
        html = gen.render(ctx)
        gen.write(html)
    except (InputValidationError, GateDependencyError, OutputValidationError) as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)
