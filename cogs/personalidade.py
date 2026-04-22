"""
╔══════════════════════════════════════════════════════════════╗
║              PERSONALIDADE DA SAYURI 🌸                      ║
║   Respostas automáticas, falas temáticas, interações         ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


class Personalidade(commands.Cog):
    """Personalidade interativa e respostas automáticas da Sayuri."""

    def __init__(self, bot):
        self.bot = bot

    def embed_padrao(self, titulo: str, descricao: str, cor=None) -> discord.Embed:
        embed = discord.Embed(title=titulo, description=descricao, color=cor or config.COR_PRIMARIA)
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        return embed

    # ── LISTENER: processar mensagens ─────────────────────────

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Processa mensagens para respostas automáticas e XP."""
        # Ignorar bots e mensagens de comando
        if message.author.bot:
            return
        if not message.guild:
            return
        
        conteudo = message.content.lower()
        
        # ── Sistema de XP por mensagem ────────────────────────
        if not conteudo.startswith(config.BOT_PREFIX):
            pode_xp = await db.pode_ganhar_xp(str(message.author.id), str(message.guild.id))
            if pode_xp:
                novo_nivel, levou_up = await db.atualizar_xp(
                    str(message.author.id), str(message.guild.id), config.XP_POR_MENSAGEM
                )
                if levou_up and novo_nivel:
                    try:
                        await message.channel.send(embed=self.embed_padrao(
                            "⬆️ Level Up!",
                            f"Parabéns, **{message.author.display_name}**! 🎉\n\n"
                            f"Você alcançou o **Nível {novo_nivel}**!\n"
                            f"*Sayuri aplaude com entusiasmo~ 🌸📖*",
                            config.COR_SUCESSO
                        ))
                    except Exception:
                        pass
        
        # ── Verificar blacklist ───────────────────────────────
        guild_config = await db.get_config_guild(str(message.guild.id))
        import json
        blacklist = json.loads(guild_config.get("blacklist", "[]"))
        if str(message.author.id) in blacklist:
            return
        
        # ── Respostas automáticas temáticas ───────────────────
        
        # Boa noite
        if any(bn in conteudo for bn in ["boa noite", "good night", "oyasumi", "buenas noches"]):
            resp = random.choice(config.FRASES_BOA_NOITE)
            await message.channel.send(resp)
            return
        
        # Bom dia
        if any(bd in conteudo for bd in ["bom dia", "good morning", "ohayou", "buenos dias"]):
            resp = random.choice(config.FRASES_BOM_DIA)
            await message.channel.send(resp)
            return
        
        # Menção ao poema
        if "poema" in conteudo or "poesia" in conteudo:
            try:
                await message.add_reaction("📖")
            except Exception:
                pass
        
        # Menção ao bot pelo nome ou @
        bot_mencionado = (
            self.bot.user in message.mentions or
            config.BOT_NAME.lower() in conteudo or
            "sayuri" in conteudo
        )
        
        if bot_mencionado and not conteudo.startswith(config.BOT_PREFIX):
            resp = random.choice(config.FRASES_SAYURI)
            await message.channel.send(f"*{resp}*")
            return
        
        # Reação aleatória (5% de chance)
        if random.randint(1, 100) <= 5 and len(conteudo) > 10:
            emojis_reativos = ["🌸", "💕", "📖", "✨", "🎀", "⭐", "🍃"]
            try:
                await message.add_reaction(random.choice(emojis_reativos))
            except Exception:
                pass

    # ── LISTENER: boas-vindas ──────────────────────────────────

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        """Dá boas-vindas a novos membros."""
        guild_config = await db.get_config_guild(str(member.guild.id))
        
        # Registrar usuário e dar moedas iniciais
        await db.registrar_usuario(str(member.id), str(member.guild.id))
        await db.desbloquear_conquista(str(member.id), str(member.guild.id), "bem_vindo")
        
        # Canal de boas-vindas
        canal_id = guild_config.get("canal_boas_vindas")
        if not canal_id:
            return
        
        canal = member.guild.get_channel(int(canal_id))
        if not canal:
            return
        
        # Mensagem personalizada ou padrão
        mensagem_custom = guild_config.get("mensagem_boas_vindas")
        
        embed = discord.Embed(
            title=f"🌸 Bem-vindo(a) ao Clube!",
            description=(
                mensagem_custom.replace("{user}", member.mention)
                if mensagem_custom else
                f"*Sayuri se levanta da cadeira e sorri timidamente...*\n\n"
                f"Bem-vindo(a) ao clube, **{member.display_name}**! 💕\n\n"
                f"Você recebeu {config.MOEDA_EMOJI} **{config.MOEDA_INICIAL:,}** {config.MOEDA_NOME} de presente!\n\n"
                f"Use `{config.BOT_PREFIX}help` para ver os comandos~ 🌸"
            ),
            color=config.COR_PRIMARIA
        )
        embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        embed.add_field(
            name="🌸 Pétalas Iniciais",
            value=f"{config.MOEDA_EMOJI} {config.MOEDA_INICIAL:,}",
            inline=True
        )
        embed.add_field(
            name="👥 Membros",
            value=str(member.guild.member_count),
            inline=True
        )
        
        await canal.send(member.mention, embed=embed)

    # ── COMANDOS: !sayuri fale/poema/humor/conselho ────────────

    @commands.group(name="sayuri", invoke_without_command=True)
    async def sayuri_cmd(self, ctx):
        """Grupo de comandos de interação com a Sayuri."""
        embed = self.embed_padrao(
            "🌸 Oi! Eu sou a Sayuri~",
            "Comandos disponíveis:\n\n"
            f"`{config.BOT_PREFIX}sayuri fale` — Sayuri fala uma frase\n"
            f"`{config.BOT_PREFIX}sayuri poema` — Sayuri escreve um poema\n"
            f"`{config.BOT_PREFIX}sayuri humor` — Humor do dia da Sayuri\n"
            f"`{config.BOT_PREFIX}sayuri conselho` — Um conselho filosófico\n\n"
            f"*Sayuri sorri com as bochechas rosadas~ 💕*"
        )
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)
        await ctx.send(embed=embed)

    @sayuri_cmd.command(name="fale", aliases=["falar", "diz", "dizer"])
    async def sayuri_fale(self, ctx):
        """Sayuri diz uma frase temática aleatória."""
        frase = random.choice(config.FRASES_SAYURI)
        embed = self.embed_padrao(
            "🌸 Sayuri diz...",
            f"*{frase}*"
        )
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)
        await ctx.send(embed=embed)

    @sayuri_cmd.command(name="poema", aliases=["poem", "escreve"])
    async def sayuri_poema(self, ctx):
        """Sayuri 'escreve' um poema."""
        poema = random.choice(config.POEMAS_SAYURI)
        embed = self.embed_padrao(
            "📜 Um Poema da Sayuri",
            f"*Sayuri pega o caderno e escreve com cuidado...*\n\n"
            f"```\n{poema}\n```\n\n"
            f"*Sayuri fecha o caderno timidamente~ 🌸*"
        )
        await ctx.send(embed=embed)

    @sayuri_cmd.command(name="humor", aliases=["mood", "sentimento"])
    async def sayuri_humor(self, ctx):
        """Sayuri descreve como está se sentindo hoje."""
        humor = random.choice(config.HUMORES_SAYURI)
        embed = self.embed_padrao(
            "🌡️ Humor da Sayuri",
            f"*Sayuri para por um momento e reflete...*\n\n"
            f"{humor}\n\n"
            f"*...ela volta a escrever em seu caderno~ 📖*"
        )
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)
        await ctx.send(embed=embed)

    @sayuri_cmd.command(name="conselho", aliases=["advice", "sabedoria"])
    async def sayuri_conselho(self, ctx):
        """Sayuri dá um conselho filosófico e fofo."""
        conselho = random.choice(config.CONSELHOS_SAYURI)
        embed = self.embed_padrao(
            "✨ Conselho da Sayuri",
            f"*Sayuri pousa o lápis e te olha nos olhos...*\n\n"
            f"💭 *\"{conselho}\"*\n\n"
            f"*...e sorri antes de voltar para o livro~ 🌸*"
        )
        await ctx.send(embed=embed)

    # ── !help personalizado ───────────────────────────────────

    @commands.command(name="ajuda", aliases=["help", "comandos", "menu"])
    async def ajuda(self, ctx):
        """Mostra todos os comandos disponíveis."""
        p = config.BOT_PREFIX
        embed = discord.Embed(
            title=f"🌸 {config.BOT_NAME} — Guia do Clube",
            description="*Bem-vindo ao Clube da Literatura! Aqui está tudo que Sayuri pode fazer~ 💕*",
            color=config.COR_PRIMARIA
        )
        
        embed.add_field(
            name="💰 Economia",
            value=(
                f"`{p}saldo` `{p}daily` `{p}work`\n"
                f"`{p}pagar @user valor` `{p}roubar @user`\n"
                f"`{p}loja` `{p}comprar #` `{p}inventario`"
            ),
            inline=False
        )
        embed.add_field(
            name="🎰 Apostas",
            value=(
                f"`{p}slots valor` `{p}blackjack valor`\n"
                f"`{p}dado valor numero` `{p}moeda valor cara/coroa`\n"
                f"`{p}adivinhe valor` `{p}corrida valor cavalo`\n"
                f"`{p}roleta valor aposta` `{p}duelo @user valor`"
            ),
            inline=False
        )
        embed.add_field(
            name="🎮 Jogos",
            value=(
                f"`{p}trivia` `{p}8ball pergunta` `{p}rps pedra/papel/tesoura`\n"
                f"`{p}wordle` `{p}pescar` `{p}minerar`"
            ),
            inline=False
        )
        embed.add_field(
            name="👤 Perfil",
            value=(
                f"`{p}perfil` `{p}sobremim texto` `{p}titulo nome`\n"
                f"`{p}poema texto` `{p}meuspoemas` `{p}conquistas`"
            ),
            inline=False
        )
        embed.add_field(
            name="💕 Social",
            value=(
                f"`{p}abracar @user` `{p}beijar @user` `{p}tapa @user`\n"
                f"`{p}confete @user` `{p}elogiar @user` `{p}clima`\n"
                f"`{p}casamento @user` `{p}divorcio` `{p}parceiro`"
            ),
            inline=False
        )
        embed.add_field(
            name="🏆 Ranking",
            value=f"`{p}top` `{p}toplevel` `{p}topgamblers` `{p}meurank`",
            inline=False
        )
        embed.add_field(
            name="🌸 Sayuri",
            value=f"`{p}sayuri fale` `{p}sayuri poema` `{p}sayuri humor` `{p}sayuri conselho`",
            inline=False
        )
        embed.add_field(
            name="🔧 Admin",
            value=f"`{p}addmoedas` `{p}removermoedas` `{p}resetaruser` `{p}setprefix` `{p}setcanal` `{p}boasvindas` `{p}additem` `{p}blacklist` `{p}stats`",
            inline=False
        )
        
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura | Use {p}sayuri para interagir!",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        
        if self.bot.user.avatar:
            embed.set_thumbnail(url=self.bot.user.avatar.url)
        
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Personalidade(bot))