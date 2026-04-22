"""
╔══════════════════════════════════════════════════════════════╗
║              SISTEMA DE ECONOMIA 🌸                          ║
║   Comandos: saldo, daily, work, pagar, roubar, loja          ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
from datetime import datetime, timedelta
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


class Economia(commands.Cog):
    """Sistema de economia virtual do servidor."""

    def __init__(self, bot):
        self.bot = bot

    def embed_padrao(self, titulo: str, descricao: str, cor=None) -> discord.Embed:
        """Cria um embed com o padrão visual do bot."""
        embed = discord.Embed(
            title=titulo,
            description=descricao,
            color=cor or config.COR_PRIMARIA
        )
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        return embed

    # ── !saldo / !bal ─────────────────────────────────────────

    @commands.command(name="saldo", aliases=["bal", "carteira", "moedas"])
    async def saldo(self, ctx, membro: discord.Member = None):
        """Mostra seu saldo de Pétalas ou o de outro membro."""
        alvo = membro or ctx.author
        usuario = await db.get_usuario(str(alvo.id), str(ctx.guild.id))
        
        embed = self.embed_padrao(
            f"💰 Carteira de {alvo.display_name}",
            f"{config.MOEDA_EMOJI} **{usuario['saldo']:,}** {config.MOEDA_NOME}"
        )
        embed.set_thumbnail(url=alvo.avatar.url if alvo.avatar else alvo.default_avatar.url)
        embed.add_field(name="🏆 Nível", value=str(usuario["nivel"]), inline=True)
        embed.add_field(name="⭐ XP", value=str(usuario["xp"]), inline=True)
        embed.add_field(name="🎰 Vitórias", value=str(usuario["vitorias"]), inline=True)
        await ctx.send(embed=embed)

    # ── !daily ────────────────────────────────────────────────

    @commands.command(name="daily", aliases=["diario"])
    async def daily(self, ctx):
        """Receba sua recompensa diária de Pétalas!"""
        usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        agora = datetime.utcnow()
        
        if usuario["ultimo_daily"]:
            ultimo = datetime.fromisoformat(usuario["ultimo_daily"])
            proximo = ultimo + timedelta(seconds=config.DAILY_COOLDOWN)
            
            if agora < proximo:
                tempo_restante = proximo - agora
                horas = int(tempo_restante.total_seconds() // 3600)
                minutos = int((tempo_restante.total_seconds() % 3600) // 60)
                
                embed = self.embed_padrao(
                    "⏰ Daily já coletado!",
                    f"Sayuri guarda suas pétalas com carinho...\n\nRetorne em **{horas}h {minutos}m** para o próximo daily~ 🌸",
                    config.COR_AVISO
                )
                await ctx.send(embed=embed)
                return
        
        # Conceder daily
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), config.DAILY_REWARD)
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "ultimo_daily", agora.isoformat())
        
        usuario_atualizado = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        
        embed = self.embed_padrao(
            "🌸 Daily Coletado!",
            f"Sayuri entrega um buquê de pétalas para você~ 💕\n\n"
            f"Você recebeu: {config.MOEDA_EMOJI} **+{config.DAILY_REWARD:,}** {config.MOEDA_NOME}\n"
            f"Saldo total: {config.MOEDA_EMOJI} **{usuario_atualizado['saldo']:,}**",
            config.COR_SUCESSO
        )
        await ctx.send(embed=embed)

    # ── !work ─────────────────────────────────────────────────

    @commands.command(name="work", aliases=["trabalhar", "trabalho"])
    async def work(self, ctx):
        """Trabalhe para ganhar Pétalas!"""
        usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        agora = datetime.utcnow()
        
        if usuario["ultimo_work"]:
            ultimo = datetime.fromisoformat(usuario["ultimo_work"])
            proximo = ultimo + timedelta(seconds=config.WORK_COOLDOWN)
            
            if agora < proximo:
                tempo_restante = proximo - agora
                minutos = int(tempo_restante.total_seconds() // 60)
                segundos = int(tempo_restante.total_seconds() % 60)
                
                embed = self.embed_padrao(
                    "😴 Você já trabalhou!",
                    f"Descanse um pouco antes de voltar ao clube...\n\nRetorne em **{minutos}m {segundos}s**~ 🌸",
                    config.COR_AVISO
                )
                await ctx.send(embed=embed)
                return
        
        # Calcular ganho
        ganho = random.randint(config.WORK_REWARD_MIN, config.WORK_REWARD_MAX)
        trabalho = random.choice(config.TRABALHOS).format(
            valor=f"{ganho:,}", moeda=config.MOEDA_NOME
        )
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "ultimo_work", agora.isoformat())
        
        embed = self.embed_padrao(
            "💼 Trabalho Concluído!",
            f"**{ctx.author.display_name}** {trabalho}\n\n"
            f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}** {config.MOEDA_NOME}",
            config.COR_SUCESSO
        )
        await ctx.send(embed=embed)

    # ── !pagar ────────────────────────────────────────────────

    @commands.command(name="pagar", aliases=["transferir", "dar"])
    async def pagar(self, ctx, membro: discord.Member, valor: int):
        """Transfira Pétalas para outro membro."""
        if membro.bot:
            await ctx.send(embed=self.embed_padrao(
                "❌ Erro", "Você não pode transferir para bots!", config.COR_ERRO
            ))
            return
        
        if membro.id == ctx.author.id:
            await ctx.send(embed=self.embed_padrao(
                "❌ Erro", "Você não pode transferir para si mesmo!", config.COR_ERRO
            ))
            return
        
        if valor <= 0:
            await ctx.send(embed=self.embed_padrao(
                "❌ Erro", "O valor precisa ser maior que 0!", config.COR_ERRO
            ))
            return
        
        remetente = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        
        if remetente["saldo"] < valor:
            embed = self.embed_padrao(
                "💔 Saldo Insuficiente!",
                f"Você só tem {config.MOEDA_EMOJI} **{remetente['saldo']:,}** {config.MOEDA_NOME}...\n"
                f"Sayuri olha com tristeza~ 🌸",
                config.COR_ERRO
            )
            await ctx.send(embed=embed)
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        await db.atualizar_saldo(str(membro.id), str(ctx.guild.id), valor)
        
        embed = self.embed_padrao(
            "💸 Transferência Realizada!",
            f"**{ctx.author.display_name}** enviou {config.MOEDA_EMOJI} **{valor:,}** {config.MOEDA_NOME} "
            f"para **{membro.display_name}**~ 💕\n\nQue gesto gentil! Sayuri aprova~ 🌸",
            config.COR_SUCESSO
        )
        await ctx.send(embed=embed)

    # ── !roubar ───────────────────────────────────────────────

    @commands.command(name="roubar", aliases=["furtar", "roubo"])
    async def roubar(self, ctx, vitima: discord.Member):
        """Tente roubar Pétalas de outro membro! (arriscado!)"""
        if vitima.bot:
            await ctx.send(embed=self.embed_padrao(
                "❌ Erro", "Você não pode roubar de bots!", config.COR_ERRO
            ))
            return
        
        if vitima.id == ctx.author.id:
            await ctx.send(embed=self.embed_padrao(
                "❌ Erro", "Roubar de si mesmo? Sayuri ri~ 🌸", config.COR_ERRO
            ))
            return
        
        ladrão = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        alvo = await db.get_usuario(str(vitima.id), str(ctx.guild.id))
        agora = datetime.utcnow()
        
        # Verificar cooldown
        if ladrão["ultimo_roubo"]:
            ultimo = datetime.fromisoformat(ladrão["ultimo_roubo"])
            if agora - ultimo < timedelta(seconds=config.ROUBO_COOLDOWN):
                tempo_restante = timedelta(seconds=config.ROUBO_COOLDOWN) - (agora - ultimo)
                minutos = int(tempo_restante.total_seconds() // 60)
                await ctx.send(embed=self.embed_padrao(
                    "⏰ Calma!",
                    f"Sayuri te olha com desconfiança...\nAguarde **{minutos}m** antes de tentar novamente~ 🌸",
                    config.COR_AVISO
                ))
                return
        
        if alvo["saldo"] < config.ROUBO_MINIMO:
            await ctx.send(embed=self.embed_padrao(
                "😅 Vítima Sem Dinheiro!",
                f"**{vitima.display_name}** não tem {config.MOEDA_EMOJI} suficientes para roubar...\n"
                f"Sayuri balança a cabeça com pena~ 🌸",
                config.COR_AVISO
            ))
            return
        
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "ultimo_roubo", agora.isoformat())
        
        # Rolagem de sorte
        sucesso = random.randint(1, 100) <= config.ROUBO_CHANCE_SUCESSO
        
        if sucesso:
            # Roubo bem-sucedido: roubar 10-30% do saldo da vítima
            porcentagem = random.uniform(0.10, 0.30)
            valor_roubado = max(1, int(alvo["saldo"] * porcentagem))
            
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), valor_roubado)
            await db.atualizar_saldo(str(vitima.id), str(ctx.guild.id), -valor_roubado)
            
            embed = self.embed_padrao(
                "🦹 Roubo Bem-sucedido!",
                f"Shhh... **{ctx.author.display_name}** roubou {config.MOEDA_EMOJI} **{valor_roubado:,}** "
                f"de **{vitima.display_name}** sem que ninguém visse!\n\n"
                f"*Sayuri finge não ter visto nada...* 👀🌸",
                config.COR_AVISO
            )
        else:
            # Falhou: pagar multa
            multa = min(config.ROUBO_MULTA_FALHA, ladrão["saldo"])
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -multa)
            
            embed = self.embed_padrao(
                "🚨 Flagrado!",
                f"**{ctx.author.display_name}** foi pego tentando roubar **{vitima.display_name}**!\n\n"
                f"Pagou uma multa de {config.MOEDA_EMOJI} **{multa:,}** {config.MOEDA_NOME}...\n"
                f"*Sayuri balança a cabeça com desaprovação~ 📖*",
                config.COR_ERRO
            )
        
        await ctx.send(embed=embed)

    # ── !loja ─────────────────────────────────────────────────

    @commands.command(name="loja", aliases=["shop", "mercado"])
    async def loja(self, ctx):
        """Mostra a loja do servidor."""
        await db.inicializar_loja_padrao(str(ctx.guild.id))
        itens = await db.get_loja(str(ctx.guild.id))
        
        if not itens:
            await ctx.send(embed=self.embed_padrao(
                "🏪 Loja Vazia",
                "A loja ainda não tem itens!\nUm admin pode adicionar com `!additem`~ 🌸",
                config.COR_AVISO
            ))
            return
        
        embed = self.embed_padrao(
            "🏪 Loja do Clube da Literatura",
            "Bem-vinda à loja, Sayuri organiza tudo com capricho~ 🌸\n"
            "Use `!comprar [número]` para comprar!"
        )
        
        for i, item in enumerate(itens, 1):
            embed.add_field(
                name=f"`{i}.` {item['nome']}",
                value=f"💰 {item['preco']:,} {config.MOEDA_EMOJI}\n📝 {item['descricao']}\n🏷️ *{item['tipo']}*",
                inline=False
            )
        
        await ctx.send(embed=embed)

    # ── !comprar ──────────────────────────────────────────────

    @commands.command(name="comprar", aliases=["buy", "adquirir"])
    async def comprar(self, ctx, numero: int):
        """Compra um item da loja pelo número."""
        await db.inicializar_loja_padrao(str(ctx.guild.id))
        itens = await db.get_loja(str(ctx.guild.id))
        
        if numero < 1 or numero > len(itens):
            await ctx.send(embed=self.embed_padrao(
                "❌ Item Inválido",
                f"Use um número entre 1 e {len(itens)}. Use `!loja` para ver os itens~ 🌸",
                config.COR_ERRO
            ))
            return
        
        item = itens[numero - 1]
        sucesso, mensagem = await db.comprar_item(str(ctx.author.id), str(ctx.guild.id), item["id"])
        
        if sucesso:
            embed = self.embed_padrao(
                "🛍️ Compra Realizada!",
                f"Sayuri embrulha **{mensagem}** com um laço de fita~ 🎀\n\n"
                f"O item foi adicionado ao seu inventário! Use `!inventario` para ver~ 💕",
                config.COR_SUCESSO
            )
        else:
            embed = self.embed_padrao(
                "❌ Compra Falhou",
                f"*{mensagem}*\nSayuri suspira suavemente~ 🌸",
                config.COR_ERRO
            )
        
        await ctx.send(embed=embed)

    # ── !inventario ───────────────────────────────────────────

    @commands.command(name="inventario", aliases=["inv", "mochila", "itens"])
    async def inventario(self, ctx, membro: discord.Member = None):
        """Mostra seu inventário."""
        alvo = membro or ctx.author
        itens = await db.get_inventario(str(alvo.id), str(ctx.guild.id))
        
        if not itens:
            embed = self.embed_padrao(
                "🎒 Inventário Vazio",
                f"{'Seu' if alvo == ctx.author else f'O inventário de **{alvo.display_name}**'} "
                f"inventário está vazio...\nVisite a `!loja` para comprar itens~ 🌸"
            )
        else:
            descricao = ""
            for item in itens:
                equipado = " ✅" if item["equipado"] else ""
                descricao += f"• **{item['item_nome']}** *(#{item['tipo']})*{equipado}\n"
            
            embed = self.embed_padrao(
                f"🎒 Inventário de {alvo.display_name}",
                descricao
            )
        
        embed.set_thumbnail(url=alvo.avatar.url if alvo.avatar else alvo.default_avatar.url)
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Economia(bot))