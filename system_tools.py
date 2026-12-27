import shutil
from langchain_core.tools import tool
import psutil

@tool
def check_storage() -> dict:
    """Check laptop C drive total, used and free storage in GB."""

    total, used, free = shutil.disk_usage("C:\\")
    return {
        "total_gb": round(total / 1e9, 2),
        "used_gb": round(used / 1e9, 2),
        "free_gb": round(free / 1e9, 2),
    }

@tool
def check_system_health() -> dict:
    """Check current CPU usage and RAM consumption."""
    memory = psutil.virtual_memory()
    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "ram_total_gb": round(memory.total / 1e9, 2),
        "ram_available_gb": round(memory.available / 1e9, 2),
        "ram_percent": memory.percent
    }

if __name__ == "__main__":
    print(check_storage.invoke({}))
    print(check_system_health.invoke({}))