"""
╔══════════════════════════════════════════════════════════════╗
║              COMANDOS SOCIAIS 💕                             ║
║   Abraçar, beijar, casamento, elogiar, clima                 ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import random
import aiohttp
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


# GIFs temáticos por categoria (usando nekos.best API pública)
GIF_URLS = {
    "abracar": "https://nekos.best/api/v2/hug",
    "beijar": "https://nekos.best/api/v2/kiss",
    "tapa": "https://nekos.best/api/v2/slap",
    "confete": None  # Fallback para emoji
}

FRASES_ABRA = [
    "envolve {alvo} em um abraço quentinho~ 🌸",
    "corre e abraça {alvo} com força! 💕",
    "dá um abraço de urso em {alvo}~ 🐻",
    "abraça {alvo} timidamente... as bochechas rosadas~ 🌸"
]

FRASES_BEIJO = [
    "dá um beijinho fofo na bochecha de {alvo}~ 💋",
    "beija a testa de {alvo} com carinho~ 💕",
    "rouba um beijo rápido de {alvo}~ 🌸",
    "beija {alvo} com as bochechas coradas... 💗"
]

FRASES_TAPA = [
    "dá um tapa leve em {alvo}! Eita! 👋",
    "esfrega um tapa caloroso em {alvo}~ 💥",
    "SLAP! {alvo} ficou surpreso! 👋",
    "tapa {alvo} com luva de pelúcia~ 🌸👋"
]

FRASES_ELOGIO = [
    "{alvo} é uma das pessoas mais incríveis do clube! 🌸",
    "Sayuri acredita que {alvo} tem um coração lindo~ 💕",
    "{alvo} é mais brilhante que todas as estrelas do céu! ⭐",
    "O clube da literatura seria mais triste sem {alvo}~ 📖",
    "{alvo} deve escrever poemas — sua alma é artística! ✏️",
    "Sayuri corou ao pensar no quanto admira {alvo}~ 🌸💕"
]

CLIMAS_EMOCIONAIS = [
    "☀️ **Ensolarado e animado!** O servidor está cheio de energia positiva hoje!",
    "🌸 **Primaveral e poético!** Inspiração flutua no ar como pétalas!",
    "🌧️ **Melancólico e profundo...** Bom dia para escrever poemas tristes~",
    "⛅ **Nublado mas esperançoso.** Há algo misterioso no ar...",
    "🌈 **Arco-íris emocional!** Sentimentos misturados — mas todos bonitos~",
    "🌙 **Misterioso e sonhador...** O clube está em modo reflexivo hoje.",
    "💕 **Romántico e nostálgico!** Algo no ar faz o coração apertar~",
    "⚡ **Elétrico e agitado!** Energias intensas circulam pelo clube!"
]


class Social(commands.Cog):
    """Comandos sociais e interativos."""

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

    async def buscar_gif(self, categoria: str) -> str | None:
        """Busca um GIF da API nekos.best."""
        url = GIF_URLS.get(categoria)
        if not url:
            return None
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status == 200:
                        dados = await resp.json()
                        return dados["results"][0]["url"]
        except Exception:
            pass
        return None

    # ── !abracar ──────────────────────────────────────────────

    @commands.command(name="abracar", aliases=["abraco", "hug", "abrace"])
    async def abracar(self, ctx, membro: discord.Member):
        """🤗 Dê um abraço em alguém!"""
        if membro.id == ctx.author.id:
            await ctx.send(embed=self.embed_padrao(
                "🤗 Auto-abraço!",
                f"**{ctx.author.display_name}** se abraça para se sentir melhor~ 🌸\n"
                f"*Sayuri ri ternamente...*",
                config.COR_PRIMARIA
            ))
            return
        
        frase = random.choice(FRASES_ABRA).format(alvo=membro.display_name)
        gif_url = await self.buscar_gif("abracar")
        
        embed = self.embed_padrao(
            "🤗 Abraço!",
            f"**{ctx.author.display_name}** {frase}"
        )
        if gif_url:
            embed.set_image(url=gif_url)
        
        await ctx.send(embed=embed)

    # ── !beijar ───────────────────────────────────────────────

    @commands.command(name="beijar", aliases=["beijo", "kiss", "beije"])
    async def beijar(self, ctx, membro: discord.Member):
        """💋 Dê um beijo em alguém!"""
        frase = random.choice(FRASES_BEIJO).format(alvo=membro.display_name)
        gif_url = await self.buscar_gif("beijar")
        
        embed = self.embed_padrao(
            "💋 Beijo!",
            f"**{ctx.author.display_name}** {frase}"
        )
        if gif_url:
            embed.set_image(url=gif_url)
        
        await ctx.send(embed=embed)

    # ── !tapa ─────────────────────────────────────────────────

    @commands.command(name="tapa", aliases=["slap", "esbofetear"])
    async def tapa(self, ctx, membro: discord.Member):
        """👋 Dê um tapa (brincadeira!) em alguém!"""
        if membro.id == ctx.author.id:
            await ctx.send(embed=self.embed_padrao(
                "😅 Auto-tapa!",
                f"**{ctx.author.display_name}** se dá um tapa...\n*Sayuri olha confusa~ 🌸*"
            ))
            return
        
        frase = random.choice(FRASES_TAPA).format(alvo=membro.display_name)
        gif_url = await self.buscar_gif("tapa")
        
        embed = self.embed_padrao(
            "👋 Tapa!",
            f"**{ctx.author.display_name}** {frase}"
        )
        if gif_url:
            embed.set_image(url=gif_url)
        
        await ctx.send(embed=embed)

    # ── !confete ──────────────────────────────────────────────

    @commands.command(name="confete", aliases=["celebrar", "parabens", "parabéns"])
    async def confete(self, ctx, membro: discord.Member = None):
        """🎊 Jogue confete em alguém!"""
        alvo = membro or ctx.author
        confetes = "🎊🎉✨🌸💕🎀⭐🎊🎉✨"
        
        embed = self.embed_padrao(
            "🎊 Confete!",
            f"{confetes}\n\n"
            f"**{ctx.author.display_name}** joga confete em **{alvo.display_name}**!\n\n"
            f"{confetes}\n\n"
            f"*Sayuri ri e também joga confete~ 🌸*",
            config.COR_SUCESSO
        )
        await ctx.send(embed=embed)

    # ── !elogiar ──────────────────────────────────────────────

    @commands.command(name="elogiar", aliases=["elogio", "elogiar"])
    async def elogiar(self, ctx, membro: discord.Member = None):
        """💕 Elogie alguém com uma frase especial da Sayuri!"""
        alvo = membro or ctx.author
        elogio = random.choice(FRASES_ELOGIO).format(alvo=alvo.display_name)
        
        embed = self.embed_padrao(
            "💕 Elogio da Sayuri",
            f"*Sayuri se aproxima timidamente e sussurra...*\n\n"
            f"✨ {elogio}"
        )
        embed.set_thumbnail(url=alvo.avatar.url if alvo.avatar else alvo.default_avatar.url)
        await ctx.send(embed=embed)

    # ── !clima ────────────────────────────────────────────────

    @commands.command(name="clima", aliases=["atmosfera", "humor_servidor"])
    async def clima(self, ctx):
        """🌡️ Sayuri descreve o clima emocional do servidor!"""
        clima = random.choice(CLIMAS_EMOCIONAIS)
        
        embed = self.embed_padrao(
            "🌡️ Clima Emocional do Servidor",
            f"*Sayuri fecha os olhos e sente as energias ao redor...*\n\n"
            f"{clima}\n\n"
            f"*Sayuri sorri misteriosamente~ 🌸*"
        )
        await ctx.send(embed=embed)

    # ── !casamento ────────────────────────────────────────────

    @commands.command(name="casamento", aliases=["casar", "marry", "proposta"])
    async def casamento(self, ctx, membro: discord.Member):
        """💍 Peça alguém em casamento virtual!"""
        import asyncio
        
        if membro.bot:
            await ctx.send(embed=self.embed_padrao(
                "💍 Proposta Especial...",
                f"Você quer se casar com **{membro.display_name}**?\n\n"
                f"*{membro.display_name} cora levemente... mas bots não podem se casar!*\n"
                f"*Sayuri ri com carinho~ 🌸*",
                config.COR_PRIMARIA
            ))
            return
        
        if membro.id == ctx.author.id:
            await ctx.send(embed=self.embed_padrao(
                "💍 Amor-Próprio!",
                f"**{ctx.author.display_name}** decide se casar consigo mesmo!\n\n"
                f"*Sayuri aplaude essa autoestima!* 🌸💕",
                config.COR_PRIMARIA
            ))
            return
        
        # Verificar se já está casado
        autor = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        if autor.get("parceiro_id"):
            parceiro = ctx.guild.get_member(int(autor["parceiro_id"]))
            nome_parceiro = parceiro.display_name if parceiro else "alguém"
            await ctx.send(embed=self.embed_padrao(
                "💔 Você Já Está Casado!",
                f"Você está casado com **{nome_parceiro}**!\n\n"
                f"Use `!divorcio` antes de pedir outra proposta~ 🌸",
                config.COR_ERRO
            ))
            return
        
        embed = self.embed_padrao(
            "💍 Proposta de Casamento!",
            f"**{ctx.author.display_name}** ajoelha e diz:\n\n"
            f"*\"💍 {membro.display_name}, você quer se casar comigo no clube da literatura?\"*\n\n"
            f"*Sayuri segura o coração emocionada...*\n\n"
            f"**{membro.mention}**, responda `aceitar` ou `recusar` em 60 segundos~ 🌸",
            config.COR_PRIMARIA
        )
        await ctx.send(embed=embed)
        
        def check(m):
            return (m.author == membro and m.channel == ctx.channel and 
                    m.content.lower() in ["aceitar", "recusar", "sim", "não", "nao"])
        
        try:
            resposta = await self.bot.wait_for("message", check=check, timeout=60.0)
        except asyncio.TimeoutError:
            await ctx.send(embed=self.embed_padrao(
                "💔 Sem Resposta...",
                f"**{membro.display_name}** ficou em silêncio...\n*Sayuri passa um lenço suavemente~ 🌸*",
                config.COR_AVISO
            ))
            return
        
        if resposta.content.lower() in ["aceitar", "sim"]:
            await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "parceiro_id", str(membro.id))
            await db.atualizar_campo(str(membro.id), str(ctx.guild.id), "parceiro_id", str(ctx.author.id))
            
            embed = self.embed_padrao(
                "💒 Casamento Virtual Realizado!",
                f"🎊 **{ctx.author.display_name}** e **{membro.display_name}** estão casados! 🎊\n\n"
                f"*Sayuri chora de emoção e joga flores de cereja~ 🌸💕*\n\n"
                f"Use `!parceiro` para ver seu par!",
                config.COR_SUCESSO
            )
        else:
            embed = self.embed_padrao(
                "💔 Proposta Recusada...",
                f"**{membro.display_name}** recusou...\n\n"
                f"*Sayuri abraça {ctx.author.display_name} suavemente...*\n"
                f"*\"Não fique triste... sua poesia ainda é linda\" 🌸*",
                config.COR_ERRO
            )
        
        await ctx.send(embed=embed)

    # ── !divorcio ─────────────────────────────────────────────

    @commands.command(name="divorcio", aliases=["separar", "divorce"])
    async def divorcio(self, ctx):
        """💔 Termine seu casamento virtual."""
        usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        
        if not usuario.get("parceiro_id"):
            await ctx.send(embed=self.embed_padrao(
                "❌ Você Não Está Casado",
                "Você não tem um parceiro virtual... 🌸",
                config.COR_AVISO
            ))
            return
        
        parceiro_id = usuario["parceiro_id"]
        parceiro = ctx.guild.get_member(int(parceiro_id))
        nome = parceiro.display_name if parceiro else "seu parceiro"
        
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "parceiro_id", None)
        await db.atualizar_campo(parceiro_id, str(ctx.guild.id), "parceiro_id", None)
        
        await ctx.send(embed=self.embed_padrao(
            "💔 Divórcio Processado...",
            f"**{ctx.author.display_name}** e **{nome}** se separaram...\n\n"
            f"*Sayuri guarda as flores com tristeza... 🌸*\n\n"
            f"*\"Toda separação é um poema melancólico...\"*",
            config.COR_AVISO
        ))

    # ── !parceiro ─────────────────────────────────────────────

    @commands.command(name="parceiro", aliases=["esposo", "esposa", "marido", "partner"])
    async def parceiro(self, ctx, membro: discord.Member = None):
        """💕 Veja quem é seu parceiro virtual."""
        alvo = membro or ctx.author
        usuario = await db.get_usuario(str(alvo.id), str(ctx.guild.id))
        
        if not usuario.get("parceiro_id"):
            await ctx.send(embed=self.embed_padrao(
                "💔 Solteiro(a)",
                f"**{alvo.display_name}** ainda não tem parceiro virtual...\n\n"
                f"*Sayuri susurra: use `!casamento @alguem`~ 💕*"
            ))
            return
        
        parceiro = ctx.guild.get_member(int(usuario["parceiro_id"]))
        nome = parceiro.display_name if parceiro else "Pessoa misteriosa"
        
        embed = self.embed_padrao(
            "💕 Parceiro(a) Virtual",
            f"**{alvo.display_name}** está casado(a) com **{nome}**! 💒\n\n"
            f"*Sayuri sorri ternamente~ 🌸*"
        )
        if parceiro and parceiro.avatar:
            embed.set_thumbnail(url=parceiro.avatar.url)
        
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Social(bot))