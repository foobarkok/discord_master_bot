import asyncio
import datetime
import logging
import time

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)

BATTLE_INTERVAL = 60
last_battle_time: dict[int, float] = {}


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
        assert interaction.channel is not None
        assert interaction.channel.guild is not None
        if not interaction.channel.permissions_for(
            interaction.channel.guild.me
        ).view_channel:
            await interaction.response.send_message(
                "このスペースではバトルボタンBOTは使用できません", ephemeral=True
            )
            return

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
            if (
                interaction_user_id in last_battle_time
                and time.time()
                < last_battle_time[interaction_user_id] + BATTLE_INTERVAL
            ):
                await interaction.response.send_message(
                    f"バトルボタンは{BATTLE_INTERVAL}秒程度の間隔を開けて使う必要があります",
                    ephemeral=True,
                )
                return
            last_battle_time[interaction_user_id] = time.time()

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
