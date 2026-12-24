import threading
import time
from game.game_manager import game_manager
from services.control_service import next_move_command

TICK_INTERVAL = 1.0  # seconds


# =========================
# MAIN GAME LOOP
# Runs continuously in background
# =========================
def _loop():
    while True:
        for pilot_id, game in game_manager.all_items():
            try:
                # Ask control service for next command
                cmd = next_move_command(pilot_id, game)
                if cmd:
                    # Execute command in game
                    game.handle_command(cmd)
            except Exception as e:
                # Prevent loop from stopping on errors
                print(f"[GAME LOOP] pilot={pilot_id} error={e}")

        # Wait until next tick
        time.sleep(TICK_INTERVAL)


# =========================
# START GAME LOOP
# Safe to call many times: starts one thread per process
# =========================
_thread = None
_start_lock = threading.Lock()


def ensure_game_loop():
    global _thread

    with _start_lock:
        if _thread is not None and _thread.is_alive():
            return

        _thread = threading.Thread(target=_loop, daemon=True)
        _thread.start()
        print("GAME LOOP STARTED", flush=True)