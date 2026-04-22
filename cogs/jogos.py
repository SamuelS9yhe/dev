"""
╔══════════════════════════════════════════════════════════════╗
║              MINIJOGOS INTERATIVOS 🎮                        ║
║   Trivia, 8ball, RPS, Pesca, Minerar, Quiz                   ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import random
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


# Banco de perguntas de trivia
TRIVIA_PERGUNTAS = [
    {
        "pergunta": "Qual é a capital do Japão?",
        "resposta": "tokyo",
        "alternativas": ["tokyo", "osaka", "kyoto", "nagoya"],
        "dica": "É uma megacidade asiática conhecida por tecnologia e cultura pop"
    },
    {
        "pergunta": "Em que ano foi lançado o anime Naruto?",
        "resposta": "2002",
        "alternativas": ["2000", "2002", "2004", "2006"],
        "dica": "Início dos anos 2000"
    },
    {
        "pergunta": "Qual pokémon é o número 1 na Pokédex?",
        "resposta": "bulbasaur",
        "alternativas": ["bulbasaur", "charmander", "squirtle", "pikachu"],
        "dica": "É um pokémon Grama/Veneno"
    },
    {
        "pergunta": "Quantos lados tem um hexágono?",
        "resposta": "6",
        "alternativas": ["5", "6", "7", "8"],
        "dica": "Pense nas células de uma colmeia"
    },
    {
        "pergunta": "Qual é o elemento químico representado por 'Au'?",
        "resposta": "ouro",
        "alternativas": ["ouro", "prata", "cobre", "ferro"],
        "dica": "Metal precioso muito valorizado"
    },
    {
        "pergunta": "Qual personagem diz 'Eu sou seu pai' em Star Wars?",
        "resposta": "darth vader",
        "alternativas": ["darth vader", "obi-wan", "palpatine", "yoda"],
        "dica": "Usa roupa preta e respira pesado"
    },
    {
        "pergunta": "Em Sailor Moon, qual é o nome real da Sailor Moon?",
        "resposta": "usagi tsukino",
        "alternativas": ["usagi tsukino", "rei hino", "ami mizuno", "makoto kino"],
        "dica": "Tem tranças loiras em formato de lua"
    },
    {
        "pergunta": "Quantas estrelas tem a bandeira do Brasil?",
        "resposta": "27",
        "alternativas": ["25", "26", "27", "28"],
        "dica": "Representa os estados + DF"
    },
    {
        "pergunta": "Qual é o planeta mais próximo do Sol?",
        "resposta": "mercurio",
        "alternativas": ["mercurio", "venus", "terra", "marte"],
        "dica": "O menor planeta do sistema solar"
    },
    {
        "pergunta": "Qual personagem de anime ficou famoso pela frase 'Dattebayo'?",
        "resposta": "naruto",
        "alternativas": ["naruto", "sasuke", "goku", "luffy"],
        "dica": "Quer ser Hokage!"
    }
]

# Palavras para o Wordle
PALAVRAS_WORDLE = [
    "FLOR", "AMOR", "ALMA", "ROSA", "LUAR", "PENA", "BELO", "MESA",
    "VELA", "NEVE", "CHUVA", "VERDE", "PRETO", "BRANCO", "LIVRO",
    "POEMA", "CLUBE", "PAPEL", "TINTA", "VERSO"
]

# Peixes e itens de pesca
PEIXES = [
    ("🐟 Peixinho comum", 20, 50),
    ("🐠 Peixe tropical", 40, 100),
    ("🐡 Baiacu fofo", 60, 120),
    ("🦈 Tubarão pequeno", 100, 200),
    ("🎏 Koi sagrado", 150, 300),
    ("👢 Bota velha", 0, 5),
    ("🍂 Folha de cereja", 10, 30),
    ("💎 Cristal do fundo", 200, 400),
    ("📜 Carta antiga", 50, 150),
    ("🌊 Não pescou nada", 0, 0)
]

# Minérios
MINERIOS = [
    ("🪨 Pedra comum", 5, 20),
    ("🔮 Cristal azul", 50, 100),
    ("💎 Diamante rosa", 100, 250),
    ("🌸 Pétala fossilizada", 80, 180),
    ("⚙️ Engrenagem enferrujada", 10, 30),
    ("🌟 Estrela de quartzo", 150, 300),
    ("📿 Conta de jade", 60, 120),
]


class Jogos(commands.Cog):
    """Minijogos interativos do servidor."""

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

    # ── 🎯 TRIVIA ─────────────────────────────────────────────

    @commands.command(name="trivia", aliases=["pergunta", "quiz"])
    async def trivia(self, ctx):
        """🎯 Responda uma pergunta de trivia e ganhe Pétalas!"""
        pergunta = random.choice(TRIVIA_PERGUNTAS)
        alternativas = pergunta["alternativas"].copy()
        random.shuffle(alternativas)
        letras = ["A", "B", "C", "D"]
        
        opcoes = "\n".join([f"**{letras[i]})** {alt.title()}" for i, alt in enumerate(alternativas)])
        resposta_letra = letras[alternativas.index(pergunta["resposta"])]
        
        embed = self.embed_padrao(
            "🎯 Trivia do Clube!",
            f"*{pergunta['pergunta']}*\n\n{opcoes}\n\n"
            f"💡 Dica: *{pergunta['dica']}*\n\n"
            f"Responda com a letra em **30 segundos**~ 🌸"
        )
        await ctx.send(embed=embed)
        
        def check(m):
            return (m.author == ctx.author and m.channel == ctx.channel and 
                    m.content.upper() in letras)
        
        try:
            msg = await self.bot.wait_for("message", check=check, timeout=30.0)
            resposta_usuario = msg.content.upper()
            
            if resposta_usuario == resposta_letra:
                premio = random.randint(30, 80)
                await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), premio)
                embed = self.embed_padrao(
                    "✅ Resposta Correta!",
                    f"Era **{resposta_letra}) {pergunta['resposta'].title()}**!\n\n"
                    f"Ganhou: {config.MOEDA_EMOJI} **+{premio}** {config.MOEDA_NOME}!\n\n"
                    f"*Sayuri aplaude sua inteligência!* 📖🌸",
                    config.COR_SUCESSO
                )
            else:
                embed = self.embed_padrao(
                    "❌ Resposta Incorreta!",
                    f"Você respondeu **{resposta_usuario}** mas era **{resposta_letra}) {pergunta['resposta'].title()}**...\n\n"
                    f"*Sayuri sorri encorajadora: não desanime!* 🌸",
                    config.COR_ERRO
                )
        except asyncio.TimeoutError:
            embed = self.embed_padrao(
                "⏰ Tempo Esgotado!",
                f"A resposta era **{resposta_letra}) {pergunta['resposta'].title()}**...\n"
                f"*Sayuri aguardou, mas você demorou~ 🌸*",
                config.COR_AVISO
            )
        
        await ctx.send(embed=embed)

    # ── 🔮 BOLA 8 ─────────────────────────────────────────────

    @commands.command(name="8ball", aliases=["bolamágica", "oraculo", "oráculo"])
    async def bola8(self, ctx, *, pergunta: str):
        """🔮 Pergunte à bola mágica de Sayuri!"""
        resposta = random.choice(config.RESPOSTAS_8BALL)
        
        embed = self.embed_padrao(
            "🔮 Bola Mágica de Sayuri",
            f"**Sua pergunta:** *{pergunta}*\n\n"
            f"**Sayuri fecha os olhos e responde...**\n\n"
            f"✨ {resposta}"
        )
        await ctx.send(embed=embed)

    # ── ✂️ PEDRA PAPEL TESOURA ────────────────────────────────

    @commands.command(name="rps", aliases=["pptesoura", "pedrapapeltesoura"])
    async def rps(self, ctx, escolha: str, adversario: discord.Member = None):
        """✂️ Pedra, Papel e Tesoura! (pedra/papel/tesoura)"""
        opcoes_map = {
            "pedra": "🪨", "papel": "📄", "tesoura": "✂️",
            "rock": "🪨", "paper": "📄", "scissors": "✂️"
        }
        
        escolha = escolha.lower()
        if escolha not in opcoes_map:
            await ctx.send(embed=self.embed_padrao(
                "❌ Escolha Inválida",
                "Use: `pedra`, `papel` ou `tesoura`~ 🌸",
                config.COR_ERRO
            ))
            return
        
        # Normalizar para português
        escolha_norm = {"rock": "pedra", "paper": "papel", "scissors": "tesoura"}.get(escolha, escolha)
        
        if adversario and not adversario.bot:
            # Versus outro jogador
            embed = self.embed_padrao(
                "✂️ Desafio de RPS!",
                f"**{adversario.mention}**, **{ctx.author.display_name}** te desafia!\n\n"
                f"Responda com `pedra`, `papel` ou `tesoura` em 30 segundos~ 🌸"
            )
            await ctx.send(embed=embed)
            
            def check_adv(m):
                return (m.author == adversario and m.channel == ctx.channel and 
                        m.content.lower() in opcoes_map)
            
            try:
                msg = await self.bot.wait_for("message", check=check_adv, timeout=30.0)
                escolha_adv = {"rock": "pedra", "paper": "papel", "scissors": "tesoura"}.get(
                    msg.content.lower(), msg.content.lower()
                )
            except asyncio.TimeoutError:
                await ctx.send(embed=self.embed_padrao(
                    "⏰ Sem Resposta", f"{adversario.display_name} não respondeu a tempo~ 🌸", config.COR_AVISO
                ))
                return
            
            # Verificar vencedor
            ganhos = {("pedra", "tesoura"), ("tesoura", "papel"), ("papel", "pedra")}
            
            if escolha_norm == escolha_adv:
                resultado = "🤝 Empate!"
                cor = config.COR_AVISO
            elif (escolha_norm, escolha_adv) in ganhos:
                resultado = f"🏆 {ctx.author.display_name} venceu!"
                cor = config.COR_SUCESSO
            else:
                resultado = f"🏆 {adversario.display_name} venceu!"
                cor = config.COR_SUCESSO
            
            embed = self.embed_padrao(
                "✂️ Resultado!",
                f"{opcoes_map[escolha_norm]} **{ctx.author.display_name}**: {escolha_norm.title()}\n"
                f"{opcoes_map[escolha_adv]} **{adversario.display_name}**: {escolha_adv.title()}\n\n"
                f"**{resultado}**\n\n*Sayuri aplaude a batalha épica~ 🌸*",
                cor
            )
        else:
            # Versus bot
            opcoes = ["pedra", "papel", "tesoura"]
            escolha_bot = random.choice(opcoes)
            ganhos = {("pedra", "tesoura"), ("tesoura", "papel"), ("papel", "pedra")}
            
            if escolha_norm == escolha_bot:
                resultado = "🤝 Empate! Sayuri sorri timidamente~"
                cor = config.COR_AVISO
            elif (escolha_norm, escolha_bot) in ganhos:
                resultado = f"🏆 Você venceu! {random.choice(config.FRASES_VITORIA)}"
                cor = config.COR_SUCESSO
            else:
                resultado = f"💔 Sayuri venceu! {random.choice(config.FRASES_DERROTA)}"
                cor = config.COR_ERRO
            
            embed = self.embed_padrao(
                "✂️ Pedra, Papel e Tesoura!",
                f"Você: {opcoes_map[escolha_norm]} **{escolha_norm.title()}**\n"
                f"Sayuri: {opcoes_map[escolha_bot]} **{escolha_bot.title()}**\n\n"
                f"**{resultado}**",
                cor
            )
        
        await ctx.send(embed=embed)

    # ── 🎣 PESCA ──────────────────────────────────────────────

    @commands.command(name="pescar", aliases=["pesca", "fishing", "fish"])
    async def pescar(self, ctx):
        """🎣 Lance a linha e veja o que você pesca!"""
        from datetime import datetime, timedelta
        usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        agora = datetime.utcnow()
        
        if usuario["ultimo_pesca"]:
            ultimo = datetime.fromisoformat(usuario["ultimo_pesca"])
            if agora - ultimo < timedelta(seconds=config.PESCA_COOLDOWN):
                restante = timedelta(seconds=config.PESCA_COOLDOWN) - (agora - ultimo)
                minutos = int(restante.total_seconds() // 60)
                await ctx.send(embed=self.embed_padrao(
                    "⏰ Pescaria em Resfriamento",
                    f"Os peixes ainda estão fugindo...\nVolte em **{minutos} minutos**~ 🌸",
                    config.COR_AVISO
                ))
                return
        
        # Mensagem de aguardando
        msg = await ctx.send(embed=self.embed_padrao(
            "🎣 Pescando...",
            "Sayuri lança sua linha com um laço de fita~ 🎀\n\n*Aguardando um peixe...*"
        ))
        
        await asyncio.sleep(random.uniform(1.5, 3.0))
        
        # Sortear peixe
        peixe = random.choices(PEIXES, weights=[10, 8, 7, 4, 3, 8, 6, 1, 3, 10])[0]
        nome, min_val, max_val = peixe
        
        if max_val == 0:
            # Nada pescado
            await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "ultimo_pesca", agora.isoformat())
            await msg.edit(embed=self.embed_padrao(
                "🎣 Sem Sorte...",
                f"{nome}\n\n*A linha veio vazia... Sayuri suspira~ 🌸*",
                config.COR_AVISO
            ))
            return
        
        valor = random.randint(min_val, max_val)
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), valor)
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "ultimo_pesca", agora.isoformat())
        
        await msg.edit(embed=self.embed_padrao(
            "🎣 Pescou!",
            f"Você pescou: **{nome}**\n\n"
            f"Vendeu por: {config.MOEDA_EMOJI} **+{valor}** {config.MOEDA_NOME}!\n\n"
            f"*Sayuri examina o peixe com curiosidade~ 🌸*",
            config.COR_SUCESSO
        ))

    # ── ⛏️ MINERAR ────────────────────────────────────────────

    @commands.command(name="minerar", aliases=["minar", "mine", "mineracao"])
    async def minerar(self, ctx):
        """⛏️ Mine cristais e venda por Pétalas!"""
        from datetime import datetime, timedelta
        usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        agora = datetime.utcnow()
        
        if usuario["ultimo_minerar"]:
            ultimo = datetime.fromisoformat(usuario["ultimo_minerar"])
            if agora - ultimo < timedelta(seconds=config.MINERAR_COOLDOWN):
                restante = timedelta(seconds=config.MINERAR_COOLDOWN) - (agora - ultimo)
                minutos = int(restante.total_seconds() // 60)
                await ctx.send(embed=self.embed_padrao(
                    "⏰ Picareta Quebrada!",
                    f"Sua picareta precisa de descanso...\nVolte em **{minutos} minutos**~ 🌸",
                    config.COR_AVISO
                ))
                return
        
        msg = await ctx.send(embed=self.embed_padrao(
            "⛏️ Minerando...",
            "Sayuri escava com cuidado, procurando tesouros~ 🌸\n\n*Escavando...*"
        ))
        
        await asyncio.sleep(random.uniform(1.5, 2.5))
        
        minério = random.choices(MINERIOS, weights=[15, 8, 3, 5, 10, 2, 7])[0]
        nome, min_val, max_val = minério
        
        valor = random.randint(min_val, max_val)
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), valor)
        await db.atualizar_campo(str(ctx.author.id), str(ctx.guild.id), "ultimo_minerar", agora.isoformat())
        
        cor = config.COR_SUCESSO if valor > 50 else config.COR_PRIMARIA
        await msg.edit(embed=self.embed_padrao(
            "⛏️ Mineração Concluída!",
            f"Você encontrou: **{nome}**\n\n"
            f"Vendido por: {config.MOEDA_EMOJI} **+{valor}** {config.MOEDA_NOME}!\n\n"
            f"*{'Sayuri fica empolgada com o achado!' if valor > 100 else 'Sayuri poliu o mineral com carinho~ 🌸'}*",
            cor
        ))

    # ── 🔤 WORDLE ─────────────────────────────────────────────

    @commands.command(name="wordle", aliases=["palavra"])
    async def wordle(self, ctx):
        """🔤 Adivinhe a palavra em até 6 tentativas! (4-5 letras)"""
        palavra_secreta = random.choice(PALAVRAS_WORDLE)
        tentativas_max = 6
        historico = []
        
        embed = self.embed_padrao(
            "🔤 Wordle do Clube!",
            f"Adivinhe a palavra de **{len(palavra_secreta)} letras**!\n\n"
            f"🟩 = Letra correta na posição certa\n"
            f"🟨 = Letra na palavra mas fora do lugar\n"
            f"⬛ = Letra não está na palavra\n\n"
            f"Você tem **{tentativas_max} tentativas**! Digite sua palavra~ 🌸"
        )
        msg_jogo = await ctx.send(embed=embed)
        
        def check(m):
            return (m.author == ctx.author and m.channel == ctx.channel and 
                    m.content.isalpha() and len(m.content) == len(palavra_secreta))
        
        for tentativa in range(1, tentativas_max + 1):
            try:
                msg = await self.bot.wait_for("message", check=check, timeout=60.0)
                palpite = msg.content.upper()
                
                # Calcular resultado
                resultado = ""
                for i, letra in enumerate(palpite):
                    if letra == palavra_secreta[i]:
                        resultado += "🟩"
                    elif letra in palavra_secreta:
                        resultado += "🟨"
                    else:
                        resultado += "⬛"
                
                historico.append(f"`{palpite}` {resultado}")
                
                historico_texto = "\n".join(historico)
                
                if palpite == palavra_secreta:
                    premio = max(50, 200 - (tentativa - 1) * 30)
                    await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), premio)
                    
                    embed = self.embed_padrao(
                        f"🎉 Acertou na {tentativa}ª tentativa!",
                        f"{historico_texto}\n\n"
                        f"A palavra era **{palavra_secreta}**!\n"
                        f"Ganhou: {config.MOEDA_EMOJI} **+{premio}** {config.MOEDA_NOME}!\n\n"
                        f"*Sayuri aplaude! Que vocabulário incrível~ 📖🌸*",
                        config.COR_SUCESSO
                    )
                    await msg_jogo.edit(embed=embed)
                    return
                
                restam = tentativas_max - tentativa
                embed = self.embed_padrao(
                    f"🔤 Wordle — Tentativa {tentativa}/{tentativas_max}",
                    f"{historico_texto}\n\n"
                    f"{'Restam **' + str(restam) + '** tentativas~ 🌸' if restam > 0 else ''}"
                )
                await msg_jogo.edit(embed=embed)
                
            except asyncio.TimeoutError:
                await msg_jogo.edit(embed=self.embed_padrao(
                    "⏰ Tempo Esgotado!",
                    f"A palavra era **{palavra_secreta}**...\n*Sayuri cochicha a resposta~ 🌸*",
                    config.COR_ERRO
                ))
                return
        
        await msg_jogo.edit(embed=self.embed_padrao(
            "💔 Sem Tentativas!",
            f"A palavra era **{palavra_secreta}**...\n\n"
            f"{'Historico: ' + chr(10).join(historico)}\n\n"
            f"*Sayuri te consola com um sorriso~ 🌸*",
            config.COR_ERRO
        ))


async def setup(bot):
    await bot.add_cog(Jogos(bot))