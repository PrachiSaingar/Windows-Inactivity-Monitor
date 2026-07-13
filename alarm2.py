import time
import winsound
import threading
import ctypes
import msvcrt  # Windows-only

# === SETTINGS ===
INACTIVITY_LIMIT = 10  # seconds of no keyboard/mouse activity before alarm

# === STATE FLAGS ===
alarm_on = threading.Event()
monitoring_on = threading.Event()
stop_program = threading.Event()

monitoring_on.set()  # start monitoring by default


# === Windows API setup for idle time ===
class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def get_idle_time():
    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
    return millis / 1000.0


# === Alarm Thread ===
def alarm_loop():
    print("🚨 Alarm triggered! No activity detected.")
    while alarm_on.is_set() and not stop_program.is_set():
        winsound.Beep(1000, 300)
        time.sleep(0.2)
    print("✅ Alarm stopped.")


# === Monitor Thread ===
def monitor_loop():
    while not stop_program.is_set():
        if not monitoring_on.is_set():
            time.sleep(0.5)
            continue

        idle_time = get_idle_time()

        if idle_time >= INACTIVITY_LIMIT and not alarm_on.is_set():
            alarm_on.set()
            threading.Thread(target=alarm_loop, daemon=True).start()

        elif idle_time < 1 and alarm_on.is_set():
            print("✅ Activity detected, stopping alarm.")
            alarm_on.clear()

        time.sleep(0.5)


# === Keyboard Control Thread ===
def control_loop():
    print("\n🎮 Controls:")
    print("[S] → Start/Resume Monitoring")
    print("[P] → Pause Monitoring (stops alarm)")
    print("[X] → Exit Program\n")

    while not stop_program.is_set():
        if msvcrt.kbhit():
            key = msvcrt.getch().decode("utf-8").lower()

            if key == "s":
                monitoring_on.set()
                print("▶️ Monitoring started/resumed.")

            elif key == "p":
                monitoring_on.clear()
                if alarm_on.is_set():
                    alarm_on.clear()
                print("⏸️ Monitoring paused.")

            elif key == "x":
                print("🛑 Exiting program...")
                alarm_on.clear()
                monitoring_on.clear()
                stop_program.set()
                break

        time.sleep(0.2)


# === MAIN ===
if __name__ == "__main__":
    print("Starting inactivity monitor...")
    print(f"Inactivity limit: {INACTIVITY_LIMIT} seconds")

    monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
    monitor_thread.start()

    control_loop()  # runs until X is pressed

    print("Cleaning up...")
    alarm_on.clear()
    stop_program.set()
    time.sleep(1)
    print("✅ Program exited successfully.")
