import os
import asyncio
import discord
from discord.ext import commands
from discord.ui import View, Select, Button
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do .env
TOKEN = "MTUxMTQ1MzUyNTUyNjQ0NjA4Mg.Gih2Hb.HM-5NgU8LxRw-g0SWGB07TMeJK9IU-CY0n7ow0"

# Configuração de Intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ==========================
# MENU DE TICKETS
# ==========================

class TicketSelect(Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Denúncia", description="Denunciar um jogador", emoji="🚨", value="denuncia"),
            discord.SelectOption(label="Pedir UP", description="Solicitar promoção", emoji="⬆️", value="up"),
            discord.SelectOption(label="Dúvida", description="Tirar dúvidas", emoji="❓", value="duvida"),
            discord.SelectOption(label="Sugestão", description="Enviar sugestão", emoji="💡", value="sugestao")
        ]
        super().__init__(placeholder="Escolha o tipo de ticket...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        # Proteção contra erros: Garante que está rodando dentro de um servidor
        if not interaction.guild or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("❌ Este comando só funciona em servidores.", ephemeral=True)
            return

        categoria = self.values[0]

        # Configura as permissões do canal que será criado
        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            interaction.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, manage_channels=True)
        }

        # Cria o canal de texto
        canal = await interaction.guild.create_text_channel(
            name=f"{categoria}-{interaction.user.name}",
            overwrites=overwrites
        )

        # Monta a mensagem que o bot enviará dentro do ticket
        embed = discord.Embed(
            title=f"🎟️ Ticket - {categoria.upper()}",
            description=f"Olá {interaction.user.mention}!\n\nExplique sua solicitação com detalhes.",
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Ticket criado por {interaction.user.name}")

        await canal.send(content=interaction.user.mention, embed=embed, view=CloseTicketView())

        # Responde o usuário que clicou no menu
        await interaction.response.send_message(f"✅ Ticket criado: {canal.mention}", ephemeral=True)


class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())


# ==========================
# BOTÃO FECHAR TICKET
# ==========================

class CloseTicketButton(Button):
    def __init__(self):
        super().__init__(label="Fechar Ticket", emoji="🔒", style=discord.ButtonStyle.danger)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message("🔒 Fechando ticket em 5 segundos...", ephemeral=True)

        # Proteção contra erros: Garante que é um canal de texto antes de enviar/deletar
        if isinstance(interaction.channel, discord.TextChannel):
            await interaction.channel.send("⏳ O ticket será deletado em 5 segundos...")
            await asyncio.sleep(5)
            await interaction.channel.delete()


class CloseTicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CloseTicketButton())


# ==========================
# EVENTOS & COMANDOS
# ==========================

@bot.event
async def on_ready():
    print("=" * 40)
    print(f"✅ {bot.user} ONLINE E PRONTO PARA ATENDER")
    print("=" * 40)

@bot.command()
@commands.has_permissions(administrator=True)
async def painel(ctx):
    """Comando para gerar o painel de tickets (Apenas Admins)"""
    embed = discord.Embed(
        title="🎟️ BOT FÊNIX - SUPORTE",
        description="Selecione abaixo o tipo de ticket que deseja abrir.",
        color=discord.Color.orange()
    )
    await ctx.send(embed=embed, view=TicketView())

@bot.command()
async def ping(ctx):
    """Verifica o tempo de resposta do bot"""
    await ctx.send(f"🏓 Pong! {round(bot.latency * 1000)}ms")

# ==========================
# INICIAR BOT
# ==========================
if __name__ == '__main__':
    if not TOKEN:
        print("❌ TOKEN NÃO ENCONTRADO NO ARQUIVO .ENV")
    else:
        bot.run("MTUxMTQ1MzUyNTUyNjQ0NjA4Mg.Gih2Hb.HM-5NgU8LxRw-g0SWGB07TMeJK9IU-CY0n7ow0") # type: ignore