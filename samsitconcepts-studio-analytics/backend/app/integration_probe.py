"""Run one approved synthetic integration from the authorized private API pod."""
import argparse
import json

from app.integrations import OPERATIONS, Integrations, settings_from_env
from app.secure_runtime import Runtime, Settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=OPERATIONS)
    args = parser.parse_args()
    runtime = None
    integrations = None
    try:
        runtime = Runtime(Settings.from_env())
        config = settings_from_env(runtime)
        if config is None:
            raise RuntimeError("Disabled")
        integrations = Integrations(runtime, config)
        result = integrations.run(args.operation)
        # For AI, record only proof of a validated response, not raw response or prompt in logs.
        result.pop("text", None)
        print(json.dumps(result))
    except Exception:
        raise SystemExit("Integration probe failed or disabled; investigate approved service evidence") from None
    finally:
        if integrations:
            integrations.close()
        if runtime:
            runtime.close()


if __name__ == "__main__":
    main()
