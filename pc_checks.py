"""Read-only Windows checks. No model or network required."""
import re
import shutil

import psutil


def check_storage() -> dict:
    """Check laptop C drive total, used and free storage in GB."""

    total, used, free = shutil.disk_usage("C:\\")
    return {
        "total_gb": round(total / 1e9, 2),
        "used_gb": round(used / 1e9, 2),
        "free_gb": round(free / 1e9, 2),
    }

def check_system_health() -> dict:
    """Check current CPU usage and RAM consumption."""
    memory = psutil.virtual_memory()
    return {
        "cpu_percent": psutil.cpu_percent(interval=1),
        "ram_total_gb": round(memory.total / 1e9, 2),
        "ram_available_gb": round(memory.available / 1e9, 2),
        "ram_percent": memory.percent
    }


def top_memory_apps():
    """List the three largest visible processes without paths or arguments."""
    rows = []
    for proc in psutil.process_iter(["name", "memory_info"]):
        info = proc.info
        if info["name"] and info["memory_info"]:
            rows.append((info["memory_info"].rss, info["name"]))
    return sorted(rows, reverse=True)[:3]


def requested_checks(question):
    text = question.lower()
    if re.search(r"\b(rewrite|translate|rephrase|explain|don't|do not|without|example)\b", text):
        return []
    slow = re.search(r"\b(laptop|computer|pc|system)\b", text) and re.search(
        r"\b(slow|sluggish|lagging|freezing)\b", text)
    apps = re.search(r"\b(apps?|processes?|programs?)\b", text) and re.search(
        r"\b(ram|memory)\b", text) and re.search(r"\b(which|top|most|using|consuming)\b", text)
    if not (slow or apps or re.search(r"\b(check|show|my|current|available|free|usage|left)\b", text)):
        return []
    checks = []
    if slow or re.search(r"\b(ram|memory|cpu|system health)\b", text):
        checks.append(check_system_health)
    if slow or re.search(r"\b(storage|storge|disk|c drive|free space|space left)\b", text):
        checks.append(check_storage)
    if apps:
        checks.append(top_memory_apps)
    return checks


def report(check):
    result = check()
    if check is check_storage:
        return f"C: {result['free_gb']} GB free of {result['total_gb']} GB."
    if check is top_memory_apps:
        if not result:
            return "No readable process data."
        return "Largest processes by RAM:\n" + "\n".join(
            f"{name}: {size / 1e6:.0f} MB" for size, name in result)
    text = (f"CPU: {result['cpu_percent']}%\nRAM: {result['ram_percent']}% used, "
            f"{result['ram_available_gb']} GB available of {result['ram_total_gb']} GB.")
    if result["ram_percent"] >= 90:
        text += "\nMemory is tight and may contribute to slowdowns. Check Task Manager sorted by Memory."
    return text


def run_checks(checks):
    for check in checks:
        yield "tool", check.__name__
        try:
            line = report(check)
        except (OSError, psutil.Error, KeyError, TypeError):
            line = f"{check.__name__}: reading unavailable."
        yield "text", line + "\n"
