import discord
from discord.ext import commands
from control_panel_view import ControlPanelView
import asyncio
from flask import Flask
from threading import Thread
import os

# --- Angel Keep Alive System ---
app = Flask('')

@app.route('/')
def home():
    return "Angel VC System Online - By Angel"

def run():
    # Railway requires dynamic port binding
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- Bot Configuration ---
intents = discord.Intents.default()
intents.voice_states = True
intents.message_content = True
intents.members = True 

bot = commands.Bot(command_prefix="!", intents=intents)

# --- الاسم الموحد للسيستم ---
VC_SYSTEM_NAME = "Create a World" # اسم الروم الذي يدخلونه الناس
CATEGORY_NAME = "Temp" # اسم القسم الكبير

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    # Register the view for persistent buttons
    bot.add_view(ControlPanelView())
    await bot.tree.sync()
    
    # Angel Streaming Status
    await bot.change_presence(
        activity=discord.Streaming(name="By BuWael", url="https://twitch.tv/HeiL")
    )

@bot.tree.command(name="setup", description="Set up the Angel VC channels.")
async def setup(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild
    # إنشاء القسم
    category = await guild.create_category(CATEGORY_NAME)
    # إنشاء روم الدخول
    await guild.create_voice_channel(VC_SYSTEM_NAME, category=category)
    await interaction.followup.send(f"✅ {VC_SYSTEM_NAME} has been set up successfully!")

@bot.event
async def on_voice_state_update(member, before, after):
    try:
        # 1. إنشاء الرومات عند الدخول
        if after.channel and after.channel.name == VC_SYSTEM_NAME:
            guild = member.guild
            category = after.channel.category
            display_name = f" {member.display_name}'s VC"

            # DEFAULT PERMISSIONS: Public (Anyone can see and join)
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=True, connect=True),
                member: discord.PermissionOverwrite(view_channel=True, connect=True, manage_channels=True)
            }

            # Create Channels
            new_voice = await guild.create_voice_channel(name=display_name, category=category, overwrites=overwrites)
            # Link text channel to voice channel using Topic (ID)
            new_text = await guild.create_text_channel(
                name=f"angel-control", 
                category=category, 
                overwrites=overwrites, 
                topic=str(new_voice.id)
            )

            await member.move_to(new_voice)

            # Send Control Panel
            embed = discord.Embed(
                title="Angel VC Control Panel", 
                description="Use the buttons below to manage your private channel.\n"
                            "استخدم الأزرار أدناه للتحكم في الروم الخاص بك",
                color=discord.Color.blue()
            )
            embed.set_footer(text="System by Angel")
            await new_text.send(content=member.mention, embed=embed, view=ControlPanelView())

        # 2. الحذف عند الخروج
        if before.channel and before.channel.category and before.channel.category.name == CATEGORY_NAME:
            # نتأكد إنه مو روم الدخول الأساسي وإنه فاضي
            if before.channel.name != VC_SYSTEM_NAME and len(before.channel.members) == 0:
                voice_id = before.channel.id
                await before.channel.delete()
                
                # حذف الشات المرتبط (عن طريق التأكد من الـ Topic)
                for text_ch in before.channel.category.text_channels:
                    if text_ch.topic == str(voice_id):
                        await text_ch.delete()
                        break

    except Exception as e:
        print(f"⚠️ Error in Voice State: {e}")

# Run Keep Alive System
keep_alive()

# --- TOKEN SECURITY ---
# Get token from Railway Environment Variables
TOKEN = os.getenv("DISCORD_TOKEN")

if TOKEN:
    try:
        bot.run(TOKEN)
    except Exception as e:
        print(f"❌ Failed to start bot: {e}")
else:
    print("❌ ERROR: 'DISCORD_TOKEN' variable not found in Railway!")
