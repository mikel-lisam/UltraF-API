"""Deployment command helpers."""
def run(target: str = "docker", **kwargs) -> None:
    print(f"Deployment target: {target}")
    print("Use the configuration in deployments/ for your platform.")
