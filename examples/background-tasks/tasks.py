import asyncio


async def send_welcome_email(email: str) -> None:
    await asyncio.sleep(0.01)
    print(f"Welcome email queued for {email}")

async def generate_report(report_id: int) -> None:
    await asyncio.sleep(0.01)
    print(f"Report {report_id} generated")
