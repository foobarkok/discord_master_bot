import asyncio
import datetime
import logging

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)


def create_bot():
    intents = discord.Intents.default()
    intents.members = True
    bot = commands.Bot(command_prefix=commands.when_mentioned, intents=intents)

    @bot.event
    async def on_ready():
        await bot.tree.sync()
        logger.info(f"We have logged in as {bot.user}")

    @bot.tree.command(name="timeout_battle", description="バトルのために他人をtimeout")
    async def weapon(interaction: discord.Interaction):
        interaction_user_id = interaction.user.id

        notimeout_ids: set[int] = {interaction_user_id}

        assert isinstance(interaction.user, discord.Member)

        for role in interaction.user.roles:
            name = role.name
            if name.startswith("battle_"):
                for member in role.members:
                    notimeout_ids.add(member.id)

        timeouted_members: dict[int, discord.Member] = {}

        for role in interaction.user.roles:
            name = role.name
            if name.startswith("battle"):
                for member in role.members:
                    if (member.id not in notimeout_ids) and (
                        member.id not in timeouted_members
                    ):
                        timeouted_members[member.id] = member

        if timeouted_members:
            await asyncio.gather(
                *(
                    member.timeout(
                        datetime.timedelta(minutes=1.0),
                        reason="バトルボタンBOTによる攻撃",
                    )
                    for member in timeouted_members.values()
                )
            )

            await interaction.response.send_message("攻撃しました")

        else:
            await interaction.response.send_message(
                "あなたにはtimeoutする相手がいません", ephemeral=True
            )

    return bot


token_name = "BATTLE_TOKEN"
