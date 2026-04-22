"""
╔══════════════════════════════════════════════════════════════╗
║              SISTEMA DE RANKING 🏆                           ║
║   Top saldo, nível, apostadores, e posição do usuário        ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


class Ranking(commands.Cog):
    """Sistema de ranking e leaderboards."""

    def __init__(self, bot):
        self.bot = bot

    def embed_padrao(self, titulo: str, descricao: str, cor=None) -> discord.Embed:
        embed = discord.Embed(title=titulo, description=descricao, color=cor or config.COR_RANKING)
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        return embed

    MEDALHAS = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

    async def formatar_lista(self, ctx, usuarios: list, campo: str, unidade: str) -> str:
        """Formata uma lista de ranking."""
        linhas = []
        for i, u in enumerate(usuarios):
            membro = ctx.guild.get_member(int(u["user_id"]))
            nome = membro.display_name if membro else f"Usuário {u['user_id'][:4]}"
            valor = u.get(campo, 0)
            medalha = self.MEDALHAS[i] if i < len(self.MEDALHAS) else f"{i+1}."
            linhas.append(f"{medalha} **{nome}** — {valor:,} {unidade}")
        return "\n".join(linhas) if linhas else "Nenhum dado ainda~ 🌸"

    # ── !top ──────────────────────────────────────────────────

    @commands.command(name="top", aliases=["ricos", "topmoney", "leaderboard"])
    async def top(self, ctx):
        """🏆 Top 10 membros mais ricos do servidor."""
        usuarios = await db.get_top_saldo(str(ctx.guild.id))
        lista = await self.formatar_lista(ctx, usuarios, "saldo", config.MOEDA_EMOJI)
        
        embed = self.embed_padrao(
            f"💰 Top 10 — {config.MOEDA_NOME}",
            f"Os membros mais ricos do clube~ 🌸\n\n{lista}"
        )
        embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)
        await ctx.send(embed=embed)

    # ── !toplevel ─────────────────────────────────────────────

    @commands.command(name="toplevel", aliases=["topnivel", "topxp", "ranknivel"])
    async def toplevel(self, ctx):
        """📚 Top 10 membros com maior nível."""
        usuarios = await db.get_top_nivel(str(ctx.guild.id))
        
        linhas = []
        for i, u in enumerate(usuarios):
            membro = ctx.guild.get_member(int(u["user_id"]))
            nome = membro.display_name if membro else f"Usuário {u['user_id'][:4]}"
            medalha = self.MEDALHAS[i] if i < len(self.MEDALHAS) else f"{i+1}."
            linhas.append(f"{medalha} **{nome}** — Nível **{u['nivel']}** ({u['xp']} XP)")
        
        lista = "\n".join(linhas) if linhas else "Nenhum dado ainda~ 🌸"
        
        embed = self.embed_padrao(
            "📚 Top 10 — Maiores Níveis",
            f"Os membros mais experientes do clube~ 📖\n\n{lista}"
        )
        await ctx.send(embed=embed)

    # ── !topgamblers ──────────────────────────────────────────

    @commands.command(name="topgamblers", aliases=["topapostadores", "topjogadores"])
    async def topgamblers(self, ctx):
        """🎰 Top 10 maiores apostadores (por lucro líquido)."""
        usuarios = await db.get_top_apostadores(str(ctx.guild.id))
        
        linhas = []
        for i, u in enumerate(usuarios):
            membro = ctx.guild.get_member(int(u["user_id"]))
            nome = membro.display_name if membro else f"Usuário {u['user_id'][:4]}"
            medalha = self.MEDALHAS[i] if i < len(self.MEDALHAS) else f"{i+1}."
            lucro = u.get("lucro", 0)
            sinal = "+" if lucro >= 0 else ""
            linhas.append(
                f"{medalha} **{nome}** — {sinal}{lucro:,} {config.MOEDA_EMOJI} "
                f"(✅{u['vitorias']} / ❌{u['derrotas']})"
            )
        
        lista = "\n".join(linhas) if linhas else "Nenhum apostador ainda~ 🌸"
        
        embed = self.embed_padrao(
            "🎰 Top 10 — Apostadores",
            f"Ranqueados por lucro líquido (ganhos - apostados)~ 🌸\n\n{lista}"
        )
        await ctx.send(embed=embed)

    # ── !meurank ──────────────────────────────────────────────

    @commands.command(name="meurank", aliases=["rank", "minhaposicao", "posicao"])
    async def meurank(self, ctx, membro: discord.Member = None):
        """📊 Veja sua posição nos rankings."""
        alvo = membro or ctx.author
        usuario = await db.get_usuario(str(alvo.id), str(ctx.guild.id))
        posicoes = await db.get_posicao_usuario(str(alvo.id), str(ctx.guild.id))
        
        total_apostas = usuario["vitorias"] + usuario["derrotas"]
        lucro = usuario["total_ganho"] - usuario["total_apostado"]
        
        embed = self.embed_padrao(
            f"📊 Ranking de {alvo.display_name}",
            f"*A posição de {alvo.display_name} no clube~ 🌸*"
        )
        embed.set_thumbnail(url=alvo.avatar.url if alvo.avatar else alvo.default_avatar.url)
        
        embed.add_field(
            name="💰 Por Saldo",
            value=f"**#{posicoes['saldo']}** — {config.MOEDA_EMOJI} {usuario['saldo']:,}",
            inline=True
        )
        embed.add_field(
            name="📚 Por Nível",
            value=f"**#{posicoes['nivel']}** — Nível {usuario['nivel']}",
            inline=True
        )
        embed.add_field(
            name="🎰 Apostas",
            value=f"✅ {usuario['vitorias']} / ❌ {usuario['derrotas']}\nLucro: {'+' if lucro >= 0 else ''}{lucro:,} {config.MOEDA_EMOJI}",
            inline=True
        )
        
        # Verificar conquista campeão
        if posicoes["saldo"] == 1:
            await db.desbloquear_conquista(str(alvo.id), str(ctx.guild.id), "campeao")
        
        # Verificar conquista milionário
        if usuario["saldo"] >= 1_000_000:
            nova = await db.desbloquear_conquista(str(alvo.id), str(ctx.guild.id), "milionario")
            if nova:
                embed.add_field(
                    name="🏅 Nova Conquista!",
                    value="📈 **Milionário** desbloqueada!",
                    inline=False
                )
        
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Ranking(bot))