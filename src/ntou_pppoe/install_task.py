import subprocess

TASK_NAME = "NTOU-PPPoE Manager"

def create_scheduled_task(exe_path: str) -> None:
    """Create a scheduled task that runs the installed executable at user logon."""
    cmd = [
        "schtasks",
        "/Create",
        "/TN", TASK_NAME,
        "/TR", f"\"{exe_path}\"",
        "/SC", "ONLOGON",
        "/RL", "LIMITED",
        "/F",
    ]
    subprocess.run(cmd, check=True)

def delete_scheduled_task() -> None:
    cmd = ["schtasks", "/Delete", "/TN", TASK_NAME, "/F"]
    subprocess.run(cmd, check=False)  # ignore failure if not present
