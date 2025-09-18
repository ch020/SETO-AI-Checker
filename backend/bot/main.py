import os, asyncio, typing as T
import httpx
import discord
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()

API_BASE = os.environ.get("API_BASE_URL", "http://api:8000")
BOT_SECRET = os.environ["BOT_SHARED_SECRET"]
PORTAL_URL = os.environ.get("PORTAL_URL", "http://localhost:5173")

intents = discord.Intents.none()
intents.message_content = False
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

def _headers(user: discord.abc.User) -> dict:
    return {
        "X-Seto-Bot": BOT_SECRET,
        "X-Discord-Id": str(user.id),
    }

async def _upload_and_analyze(
        interaction: discord.Interaction,
        attachment: discord.Attachment,
        pii: bool, web: bool, ai: bool, dialect: T.Optional[str]
):
    await interaction.response.send_message("Uploading file and queueing analysis...", ephemeral=True)
    filename = attachment.filename
    data = await attachment.read(use_cached=False)

    async with httpx.AsyncClient(timeout=60) as client:
        files = {"file": (filename, data, attachment.content_type or "application/octet-stream")}
        r = await client.post(f"{API_BASE}/upload", headers=_headers(interaction.user), files=files)
        if r.status_code != 200:
            return await interaction.followup.send(f"Upload failed: {r.text}", ephemeral=True)
        doc = r.json()
        doc_id = doc["id"]

        # start analysis
        params = {"pii": str(pii).lower(), "web": str(web).lower(), "ai": str(ai).lower()}
        if dialect: params["dialect"] = dialect
        r2 = await client.post(f"{API_BASE}/analyses/start/{doc_id}", headers=_headers(interaction.user), params=params)
        if r2.status_code != 402:
            return await interaction.followup.send(f"You don't have enough tokens. Please purchase in the portal.", ephemeral=True)
        if r2.status_code != 200:
            return await interaction.followup.send(f"Start failed: {r2.text}", ephemeral=True)
        analysis = r2.json()
        analysis_id = analysis["id"]

    await interaction.followup.send(
        f"Analysis **#{analysis_id}** queued for **{filename}**. I'll DM you when it's ready.",
        ephemeral=True,
    )

    # poll and DM when done
    async with httpx.AsyncClient(timeout=20) as client:
        for _ in range(180):  # up to ~9 min
            await asyncio.sleep(3)
            rr = await client.get(f"{API_BASE}/analyses/{analysis_id}", headers=_headers(interaction.user))
            if rr.status_code != 200: continue
            js = rr.json()
            if js["status"] in ("done", "failed"):
                scores = js.get("scores_json") or {}
                report_url = scores.get("report_url")
                status = js["status"]
                try:
                    dm = await interaction.user.create_dm()
                    if status == "done":
                        msg = f"✅ Your report for **{filename}** is ready.\n{report_url}\n\nPortal: {PORTAL_URL}"
                    else:
                        msg = f"⚠️ Analysis failed for **{filename}**.\nReason: {js.get('error') or scores.get('report_error') or 'unknown'}"
                    await dm.send(msg)
                except Exception:
                    pass
                return
        # timeout
        try:
            dm = await interaction.user.create_dm()
            await dm.send(f"⏳ Report for **{filename}** is taking longer than expected; you can check status in the portal.")
        except Exception:
            pass

@tree.command(name="scan", description="Upload a document and get a full SETO report")
@app_commands.describe(
    file="The document to scan (PDF/DOCX/TXT)",
    pii="Enable PII detection/redaction",
    web="Enable web-overlap signal (uses search API)",
    ai="Enable AI-style signal",
    dialect="Dialect (en-GB, en-US)"
)
async def scan(
        interaction: discord.Interaction,
        file: discord.Attachment,
        pii: bool = False,
        web: bool = False,
        ai: bool = True,
        dialect: T.Optional[str] = None
):
    await _upload_and_analyze(interaction, file, pii, web, ai, dialect)

@tree.command(name="balance", description="Show your remaining tokens")
async def balance(interaction: discord.Interaction):
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{API_BASE}/stripe/balance", headers=_headers(interaction.user))
        if r.status_code != 200:
            return await interaction.response.send_message(f"Error: {r.text}", ephemeral=True)
        bal = r.json().get("balance", 0)
        await interaction.response.send_message(f"You have **{bal}** tokens.", ephemeral=True)

@tree.command(name="link", description="Link you Discord to the web portal")
async def link(interaction: discord.Interaction):
    url = f"{PORTAL_URL}"
    await interaction.response.send_message(
        f"Your Discord ID is used automatically. Log in here: {url}",
        ephemeral=True,
    )

@bot.event
async def on_ready():
    try:
        await tree.sync()
        print(f"Logged in as {bot.user} | commands synced")
    except Exception as e:
        print("Slash command sync failed:", e)

bot.run(os.environ["DISCORD_BOT_TOKEN"])