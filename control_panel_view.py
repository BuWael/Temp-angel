import discord

class ControlPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if not interaction.user.voice:
            await interaction.response.send_message("❌ You must be in your voice channel to use this!", ephemeral=True)
            return False
        # Only allow the channel manager to use buttons
        return interaction.user.voice.channel.permissions_for(interaction.user).manage_channels

    # --- LOCK / UNLOCK (Connection Control) ---
    @discord.ui.button(label="Lock", emoji="🔒", custom_id="lock", style=discord.ButtonStyle.secondary)
    async def lock_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        channel = interaction.user.voice.channel
        overwrites = channel.overwrites_for(interaction.guild.default_role)
        overwrites.connect = False
        await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
        await interaction.followup.send("🔒 Channel is now **Locked**. Others can see it but cannot join.", ephemeral=True)

    @discord.ui.button(label="Unlock", emoji="🔓", custom_id="unlock", style=discord.ButtonStyle.success)
    async def unlock_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        channel = interaction.user.voice.channel
        overwrites = channel.overwrites_for(interaction.guild.default_role)
        overwrites.connect = True
        await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
        await interaction.followup.send("🔓 Channel is now **Unlocked**. Everyone can join.", ephemeral=True)

    # --- HIDE / UNHIDE (Visibility Control) ---
    @discord.ui.button(label="Hide", emoji="🙈", custom_id="hide", style=discord.ButtonStyle.secondary)
    async def hide_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        channel = interaction.user.voice.channel
        overwrites = channel.overwrites_for(interaction.guild.default_role)
        overwrites.view_channel = False
        await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
        await interaction.followup.send("🙈 Channel is now **Hidden** from the channel list.", ephemeral=True)

    @discord.ui.button(label="Unhide", emoji="👁️", custom_id="unhide", style=discord.ButtonStyle.success)
    async def unhide_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        channel = interaction.user.voice.channel
        overwrites = channel.overwrites_for(interaction.guild.default_role)
        overwrites.view_channel = True
        await channel.set_permissions(interaction.guild.default_role, overwrite=overwrites)
        await interaction.followup.send("👁️ Channel is now **Visible** to everyone.", ephemeral=True)

    # --- OTHER UTILITIES ---
    @discord.ui.button(label="Name", emoji="📝", custom_id="name", style=discord.ButtonStyle.secondary)
    async def name_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = discord.ui.Modal(title="Change VC Name")
        modal.add_item(discord.ui.TextInput(label="New Name", placeholder="Enter name here..."))
        async def modal_callback(interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            await interaction.user.voice.channel.edit(name=modal.children[0].value)
            await interaction.followup.send(f"✅ Channel name updated.", ephemeral=True)
        modal.on_submit = modal_callback
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="Limit", emoji="👥", custom_id="limit", style=discord.ButtonStyle.secondary)
    async def limit_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = discord.ui.Modal(title="Set User Limit")
        modal.add_item(discord.ui.TextInput(label="User Limit", placeholder="0 for unlimited"))
        async def modal_callback(interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            try:
                limit = int(modal.children[0].value)
                await interaction.user.voice.channel.edit(user_limit=limit)
                await interaction.followup.send(f"👥 Limit set to **{limit}**.", ephemeral=True)
            except ValueError:
                await interaction.followup.send("❌ Please enter a valid number.", ephemeral=True)
        modal.on_submit = modal_callback
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="Ban", emoji="🚫", custom_id="ban", style=discord.ButtonStyle.danger)
    async def ban_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = discord.ui.Modal(title="Ban User from VC")
        modal.add_item(discord.ui.TextInput(label="Exact Username", placeholder="User#0000"))
        async def modal_callback(interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            member = interaction.guild.get_member_named(modal.children[0].value)
            if member:
                await interaction.user.voice.channel.set_permissions(member, connect=False)
                if member.voice and member.voice.channel == interaction.user.voice.channel:
                    await member.move_to(None)
                await interaction.followup.send(f"🚫 **{member.display_name}** banned from this VC.", ephemeral=True)
            else:
                await interaction.followup.send("❌ User not found.", ephemeral=True)
        modal.on_submit = modal_callback
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="Invite", emoji="➕", custom_id="invite", style=discord.ButtonStyle.secondary)
    async def invite_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = discord.ui.Modal(title="Invite User")
        modal.add_item(discord.ui.TextInput(label="Exact Username", placeholder="User#0000"))
        async def modal_callback(interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            member = interaction.guild.get_member_named(modal.children[0].value)
            if member:
                await interaction.user.voice.channel.set_permissions(member, connect=True, view_channel=True)
                await interaction.followup.send(f"✅ **{member.display_name}** has been invited.", ephemeral=True)
            else:
                await interaction.followup.send("❌ User not found.", ephemeral=True)
        modal.on_submit = modal_callback
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="Transfer", emoji="🔄", custom_id="transfer", style=discord.ButtonStyle.primary)
    async def transfer_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = discord.ui.Modal(title="Transfer VC Ownership")
        modal.add_item(discord.ui.TextInput(label="New Owner Username", placeholder="User#0000"))
        async def modal_callback(interaction: discord.Interaction):
            await interaction.response.defer(ephemeral=True)
            member = interaction.guild.get_member_named(modal.children[0].value)
            if member:
                # Remove current owner permissions, give to new owner
                await interaction.user.voice.channel.set_permissions(interaction.user, overwrite=None)
                await interaction.user.voice.channel.set_permissions(member, manage_channels=True, connect=True, view_channel=True)
                await interaction.followup.send(f"🔄 Ownership transferred to **{member.display_name}**.", ephemeral=True)
        modal.on_submit = modal_callback
        await interaction.response.send_modal(modal)