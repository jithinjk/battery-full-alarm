#!/usr/bin/env python3
"""Monitor macOS battery status and repeat spoken alerts while at 100%."""
from __future__ import annotations

import subprocess
import sys
import time
from dataclasses import dataclass
from typing import Callable


@dataclass
class BatteryStatus:
    """Current battery information derived from `pmset -g batt`."""

    percentage: int
    state: str
    power_source: str

    def is_full(self, threshold: int) -> bool:
        """Return True when the battery level meets the configured full threshold."""
        state_lower = self.state.lower()
        if state_lower in {"charged", "full"}:
            return True
        if self.percentage >= threshold and state_lower not in {"discharging", "drawing from battery"}:
            return True
        return False


def read_battery_status() -> BatteryStatus:
    """Run `pmset` and parse its battery output into a BatteryStatus object."""
    try:
        result = subprocess.run(
            ["pmset", "-g", "batt"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:  # pragma: no cover - depends on macOS
        raise RuntimeError("Failed to read battery status via pmset") from exc

    for line in result.stdout.splitlines():
        if "%" not in line or ";" not in line:
            continue
        tokens = line.split("\t")[-1].split(";")
        if not tokens:
            continue
        percentage_token = tokens[0].strip()
        try:
            percentage = int(percentage_token.rstrip("%"))
        except ValueError:
            continue
        state = tokens[1].strip() if len(tokens) > 1 else "unknown"
        power_source = tokens[2].strip() if len(tokens) > 2 else ""
        return BatteryStatus(percentage=percentage, state=state, power_source=power_source)

    raise RuntimeError("Unable to parse pmset battery output")


def speak_message(message: str, voice: str | None = None) -> None:
    """Speak the provided message using macOS `say` in the background."""
    text = message.strip()
    if not text:
        return
    command = ["say"]
    if voice:
        command.extend(["-v", voice])
    command.append(text)
    try:
        subprocess.Popen(command)
    except OSError:
        print("Unable to play voice notification; `say` not found.", file=sys.stderr)


THRESHOLD_PERCENT = 100
POLL_INTERVAL_SECONDS = 30.0
REPEAT_INTERVAL_SECONDS = 300.0  # 5 minutes
SPOKEN_MESSAGE = "Battery status: 100% full"
VOICE_NAME = "Samantha"


def monitor_battery(
    threshold: int,
    poll_interval: float,
    repeat_interval: float,
    on_full: Callable[[BatteryStatus], None],
) -> None:
    """Poll battery status and repeat alerts while at full charge."""
    full_since = None
    last_alert_time = None
    
    try:
        while True:
            status = read_battery_status()
            current_time = time.time()
            
            if status.is_full(threshold):
                if full_since is None:
                    # First time reaching full charge
                    full_since = current_time
                    last_alert_time = current_time
                    on_full(status)
                elif last_alert_time is None or (current_time - last_alert_time) >= repeat_interval:
                    # Time for repeat alert
                    last_alert_time = current_time
                    on_full(status)
            else:
                # Battery no longer full, reset tracking
                full_since = None
                last_alert_time = None
                
            time.sleep(max(1.0, poll_interval))
    except KeyboardInterrupt:
        print("Battery monitoring stopped by user.")


def main() -> None:
    if THRESHOLD_PERCENT < 50 or THRESHOLD_PERCENT > 100:
        raise ValueError("THRESHOLD_PERCENT must be between 50 and 100.")
    if POLL_INTERVAL_SECONDS < 5:
        raise ValueError("POLL_INTERVAL_SECONDS must be at least 5 seconds.")

    def handle_alert(status: BatteryStatus) -> None:
        print(
            f"Battery at {status.percentage}% ({status.state}). Triggering voice alert...",
            file=sys.stderr,
        )
        speak_message(SPOKEN_MESSAGE, VOICE_NAME)
        print("Alert triggered.")

    monitor_battery(THRESHOLD_PERCENT, POLL_INTERVAL_SECONDS, REPEAT_INTERVAL_SECONDS, handle_alert)


if __name__ == "__main__":
    main()
