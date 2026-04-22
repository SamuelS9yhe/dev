"""
╔══════════════════════════════════════════════════════════════╗
║              SISTEMA DE PERFIL 👤                            ║
║   Perfil, biografia, título, poemas, conquistas              ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


class Perfil(commands.Cog):
    """Sistema de perfis personalizados."""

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

    def barra_xp(self, xp: int, nivel: int, tamanho: int = 10) -> str:
        """Gera uma barra visual de XP."""
        xp_necessario = nivel * config.NIVEL_MULTIPLICADOR
        progresso = min(1.0, xp / max(1, xp_necessario))
        preenchido = int(progresso * tamanho)
        return "█" * preenchido + "░" * (tamanho - preenchido) + f" {xp}/{xp_necessario}"

    # ── !perfil ───────────────────────────────────────────────

    @commands.command(name="perfil", aliases=["profile", "eu", "card"])
    async def perfil(self, ctx, membro: discord.Member = None):
        """Exibe o perfil completo de um membro."""
        alvo = membro or ctx.author
        usuario = await db.get_usuario(str(alvo.id), str(ctx.guild.id))
        conquistas = await db.get_conquistas(str(alvo.id), str(ctx.guild.id))
        posicoes = await db.get_posicao_usuario(str(alvo.id), str(ctx.guild.id))
        
        # Calcular taxa de vitória
        total_apostas = usuario["vitorias"] + usuario["derrotas"]
        taxa = f"{int(usuario['vitorias'] / max(1, total_apostas) * 100)}%" if total_apostas > 0 else "N/A"
        
        # Calcular tempo no servidor
        membro_obj = ctx.guild.get_member(alvo.id)
        tempo_servidor = ""
        if membro_obj and membro_obj.joined_at:
            delta = discord.utils.utcnow() - membro_obj.joined_at
            dias = delta.days
            tempo_servidor = f"{dias} dias" if dias > 0 else "Hoje"
        
        titulo = usuario.get("titulo") or "Membro do Clube"
        bio = usuario.get("biografia") or "*Nenhuma biografia ainda... escreva com* `!sobremim`~ 🌸*"
        
        embed = discord.Embed(
            title=f"🌸 {alvo.display_name}",
            description=f"*{titulo}*\n\n{bio}",
            color=config.COR_PRIMARIA
        )
        
        embed.set_thumbnail(url=alvo.avatar.url if alvo.avatar else alvo.default_avatar.url)
        
        # ── Stats principais
        embed.add_field(
            name="📊 Estatísticas",
            value=(
                f"{config.MOEDA_EMOJI} **{usuario['saldo']:,}** {config.MOEDA_NOME}\n"
                f"⭐ Nível **{usuario['nivel']}**\n"
                f"📈 XP: `{self.barra_xp(usuario['xp'], usuario['nivel'])}`"
            ),
            inline=True
        )
        
        # ── Rankings
        embed.add_field(
            name="🏆 Rankings",
            value=(
                f"💰 #{posicoes['saldo']} (saldo)\n"
                f"📚 #{posicoes['nivel']} (nível)\n"
                f"⏱️ {tempo_servidor} no servidor"
            ),
            inline=True
        )
        
        # ── Apostas
        embed.add_field(
            name="🎰 Apostas",
            value=(
                f"✅ {usuario['vitorias']} vitórias\n"
                f"❌ {usuario['derrotas']} derrotas\n"
                f"📊 Taxa: {taxa}"
            ),
            inline=True
        )
        
        # ── Conquistas (últimas 6)
        if conquistas:
            emojis_conquistas = []
            for c in conquistas[:6]:
                conquista_info = config.CONQUISTAS.get(c["conquista_nome"])
                if conquista_info:
                    emojis_conquistas.append(conquista_info["emoji"])
            
            embed.add_field(
                name=f"🏅 Conquistas ({len(conquistas)})",
                value=" ".join(emojis_conquistas) if emojis_conquistas else "Nenhuma ainda~",
                inline=False
            )
        
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        
        await ctx.send(embed=embed)

    # ── !sobremim ─────────────────────────────────────────────

    @commands.command(name="sobremim", aliases=["bio", "biografia", "setbio"])
    async def sobremim(self, ctx, *, texto: str):
        """Define sua biografia no perfil."""
        if len(texto) > 150:
            await ctx.send(embed=self.embed_padrao(
                "❌ Bio Muito Longa",
                "Sua biografia não pode ter mais de **150 caracteres**!\n"
                f"Você usou {len(texto)} caracteres~ 🌸",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "biografia", texto)
        await ctx.send(embed=self.embed_padrao(
            "✅ Biografia Atualizada!",
            f"Sayuri anotou com cuidado:\n\n*\"{texto}\"*\n\n"
            f"Use `!perfil` para ver~ 🌸",
            config.COR_SUCESSO
        ))

    # ── !titulo ───────────────────────────────────────────────

    @commands.command(name="titulo", aliases=["equipartitulo", "settitle"])
    async def titulo(self, ctx, *, titulo: str):
        """Equipa um título do seu inventário."""
        inventario = await db.get_inventario(str(ctx.author.id), str(ctx.guild.id))
        titulos_disponiveis = [item["item_nome"] for item in inventario if item["item_tipo"] == "titulo"]
        
        # Verificar se possui o título
        titulo_lower = titulo.lower()
        titulo_encontrado = None
        for t in titulos_disponiveis:
            if titulo_lower in t.lower():
                titulo_encontrado = t
                break
        
        if not titulo_encontrado:
            lista = "\n".join([f"• {t}" for t in titulos_disponiveis]) if titulos_disponiveis else "Nenhum título ainda."
            await ctx.send(embed=self.embed_padrao(
                "❌ Título Não Encontrado",
                f"Você não tem este título no inventário!\n\n"
                f"**Seus títulos:**\n{lista}\n\n"
                f"Compre títulos na `!loja`~ 🌸",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "titulo", titulo_encontrado)
        await ctx.send(embed=self.embed_padrao(
            "🏷️ Título Equipado!",
            f"Você equipou o título: **{titulo_encontrado}**\n\n"
            f"*Sayuri te olha com admiração~ 🌸*",
            config.COR_SUCESSO
        ))

    # ── !poema ────────────────────────────────────────────────

    @commands.command(name="poema", aliases=["escreverpoema", "meupoema"])
    async def poema(self, ctx, *, conteudo: str):
        """Salva um poema no seu perfil."""
        if len(conteudo) > 500:
            await ctx.send(embed=self.embed_padrao(
                "❌ Poema Muito Longo",
                "O poema não pode ter mais de **500 caracteres**!",
                config.COR_ERRO
            ))
            return
        
        await db.salvar_poema(str(ctx.author.id), str(ctx.guild.id), conteudo)
        
        # Verificar conquista escritor
        poemas = await db.get_poemas(str(ctx.author.id), str(ctx.guild.id))
        if len(poemas) >= 5:
            nova = await db.desbloquear_conquista(str(ctx.author.id), str(ctx.guild.id), "escritor")
            if nova:
                await ctx.send(embed=self.embed_padrao(
                    "🏅 Conquista Desbloqueada!",
                    "📖 **Escritor** — Você salvou 5 poemas!\n\n"
                    "*Sayuri lê seus poemas com os olhos marejados de emoção~ 🌸*",
                    config.COR_SUCESSO
                ))
        
        await ctx.send(embed=self.embed_padrao(
            "📜 Poema Salvo!",
            f"*\"{conteudo}\"*\n\n"
            f"**— {ctx.author.display_name}**\n\n"
            f"Sayuri lê com os olhos brilhando~ 🌸",
            config.COR_PRIMARIA
        ))

    # ── !meuspoemas ───────────────────────────────────────────

    @commands.command(name="meuspoemas", aliases=["poemas", "verpoemas"])
    async def meuspoemas(self, ctx, membro: discord.Member = None):
        """Veja seus poemas salvos."""
        alvo = membro or ctx.author
        poemas = await db.get_poemas(str(alvo.id), str(ctx.guild.id))
        
        if not poemas:
            await ctx.send(embed=self.embed_padrao(
                "📖 Sem Poemas",
                f"{'Você ainda' if alvo == ctx.author else f'**{alvo.display_name}** ainda'} "
                f"não salvou nenhum poema...\n\n"
                f"Use `!poema [seu poema]` para escrever~ 🌸"
            ))
            return
        
        embed = self.embed_padrao(
            f"📖 Poemas de {alvo.display_name}",
            f"*{len(poemas)} poema(s) no total*"
        )
        
        for i, poema in enumerate(poemas[:5], 1):
            embed.add_field(
                name=f"Poema #{i}",
                value=f"*\"{poema['conteudo'][:100]}{'...' if len(poema['conteudo']) > 100 else ''}\"*",
                inline=False
            )
        
        await ctx.send(embed=embed)

    # ── !conquistas ───────────────────────────────────────────

    @commands.command(name="conquistas", aliases=["achievements", "medalhas"])
    async def conquistas(self, ctx, membro: discord.Member = None):
        """Veja suas conquistas desbloqueadas."""
        alvo = membro or ctx.author
        conquistas_usuario = await db.get_conquistas(str(alvo.id), str(ctx.guild.id))
        desbloqueadas = {c["conquista_nome"] for c in conquistas_usuario}
        
        embed = self.embed_padrao(
            f"🏅 Conquistas de {alvo.display_name}",
            f"*{len(desbloqueadas)}/{len(config.CONQUISTAS)} conquistas desbloqueadas*"
        )
        
        for key, info in config.CONQUISTAS.items():
            if key in desbloqueadas:
                embed.add_field(
                    name=f"✅ {info['nome']}",
                    value=info["descricao"],
                    inline=True
                )
            else:
                embed.add_field(
                    name=f"🔒 ???",
                    value="*Conquista bloqueada*",
                    inline=True
                )
        
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Perfil(bot))