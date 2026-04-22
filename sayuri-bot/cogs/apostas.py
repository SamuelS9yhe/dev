"""
╔══════════════════════════════════════════════════════════════╗
║              SISTEMA DE APOSTAS 🎰                           ║
║   Slots, Blackjack, Dado, Moeda, Adivinhe, Corrida, Roleta  ║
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


class Apostas(commands.Cog):
    """Todos os jogos de apostas do servidor."""

    def __init__(self, bot):
        self.bot = bot
        # Controle de jogos ativos (blackjack, etc.)
        self.jogos_ativos = {}

    def embed_padrao(self, titulo: str, descricao: str, cor=None) -> discord.Embed:
        embed = discord.Embed(title=titulo, description=descricao, color=cor or config.COR_PRIMARIA)
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        return embed

    async def verificar_aposta(self, ctx, valor: int) -> bool:
        """Verifica se a aposta é válida. Retorna True se válida."""
        if valor < config.APOSTA_MINIMA:
            await ctx.send(embed=self.embed_padrao(
                "❌ Aposta Muito Baixa",
                f"A aposta mínima é {config.MOEDA_EMOJI} **{config.APOSTA_MINIMA:,}**~ 🌸",
                config.COR_ERRO
            ))
            return False
        
        if valor > config.APOSTA_MAXIMA:
            await ctx.send(embed=self.embed_padrao(
                "❌ Aposta Muito Alta",
                f"A aposta máxima é {config.MOEDA_EMOJI} **{config.APOSTA_MAXIMA:,}**~ 🌸",
                config.COR_ERRO
            ))
            return False
        
        usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        if usuario["saldo"] < valor:
            await ctx.send(embed=self.embed_padrao(
                "💔 Saldo Insuficiente",
                f"Você só tem {config.MOEDA_EMOJI} **{usuario['saldo']:,}** {config.MOEDA_NOME}...\n"
                f"Sayuri suspira com pena~ 🌸",
                config.COR_ERRO
            ))
            return False
        
        return True

    async def registrar_resultado(self, user_id: str, guild_id: str, ganhou: bool, valor: int):
        """Registra resultado da aposta e verifica conquistas."""
        usuario = await db.get_usuario(user_id, guild_id)
        
        await db.atualizar_campo(user_id, guild_id, "total_apostado", 
                                  usuario["total_apostado"] + valor)
        
        if ganhou:
            await db.atualizar_campo(user_id, guild_id, "vitorias", usuario["vitorias"] + 1)
            await db.atualizar_campo(user_id, guild_id, "derrotas_seguidas", 0)
            await db.atualizar_campo(user_id, guild_id, "total_ganho", 
                                      usuario["total_ganho"] + valor)
            
            # Conquista primeira vitória
            nova = await db.desbloquear_conquista(user_id, guild_id, "primeiro_lucro")
            if nova:
                return "primeiro_lucro"
        else:
            await db.atualizar_campo(user_id, guild_id, "derrotas", usuario["derrotas"] + 1)
            derrotas_seguidas = usuario["derrotas_seguidas"] + 1
            await db.atualizar_campo(user_id, guild_id, "derrotas_seguidas", derrotas_seguidas)
            
            # Conquista 10 derrotas seguidas
            if derrotas_seguidas >= 10:
                await db.desbloquear_conquista(user_id, guild_id, "tragedia")
        
        return None

    # ── 🎰 SLOTS ──────────────────────────────────────────────

    @commands.command(name="slots", aliases=["slot", "cacaniqueis", "caça-níqueis"])
    async def slots(self, ctx, valor: int):
        """🎰 Jogue nos caça-níqueis! Tente ganhar o jackpot!"""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        # Cobrar aposta
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        
        # Mensagem de girando
        msg = await ctx.send(embed=self.embed_padrao(
            "🎰 Girando...",
            "🌸 | 🌸 | 🌸\n\n*As pétalas giram no ar...*",
            config.COR_PRIMARIA
        ))
        
        await asyncio.sleep(1.5)
        
        # Gerar resultado
        emojis = config.SLOTS_EMOJIS
        rolo1 = random.choice(emojis)
        rolo2 = random.choice(emojis)
        rolo3 = random.choice(emojis)
        resultado = f"{rolo1} | {rolo2} | {rolo3}"
        
        combinacao = f"{rolo1}{rolo2}{rolo3}"
        ganho = 0
        mensagem_especial = ""
        
        # Verificar combinações
        if combinacao in config.SLOTS_MULTIPLICADORES:
            multiplicador = config.SLOTS_MULTIPLICADORES[combinacao]
            ganho = valor * multiplicador
            
            if combinacao == "🌸🌸🌸":
                mensagem_especial = f"✨ **JACKPOT!!!** ✨\nSayuri grita de alegria com pétalas voando!! 🌸🌸🌸"
                await db.desbloquear_conquista(str(ctx.author.id), str(ctx.guild.id), "jackpot")
            else:
                mensagem_especial = random.choice(config.FRASES_VITORIA)
        elif rolo1 == rolo2 or rolo2 == rolo3 or rolo1 == rolo3:
            # Par
            ganho = valor * config.SLOTS_MULTIPLICADORES["par"]
            mensagem_especial = "🎀 Par encontrado! Sayuri aplaude timidamente~"
        else:
            mensagem_especial = random.choice(config.FRASES_DERROTA)
        
        # Aplicar resultado
        if ganho > 0:
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            conquista = await self.registrar_resultado(
                str(ctx.author.id), str(ctx.guild.id), True, valor
            )
            cor = config.COR_SUCESSO
            lucro_texto = f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}** ({ganho//valor}x)"
        else:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            cor = config.COR_ERRO
            lucro_texto = f"Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**"
        
        usuario_final = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
        
        embed = self.embed_padrao("🎰 Caça-Níqueis", resultado, cor)
        embed.add_field(name="Resultado", value=lucro_texto, inline=True)
        embed.add_field(name="Saldo", value=f"{config.MOEDA_EMOJI} {usuario_final['saldo']:,}", inline=True)
        embed.add_field(name="💬 Sayuri diz:", value=mensagem_especial, inline=False)
        
        await msg.edit(embed=embed)

    # ── 🪙 CARA OU COROA ──────────────────────────────────────

    @commands.command(name="moeda", aliases=["cara", "coroa", "flip"])
    async def moeda(self, ctx, valor: int, escolha: str):
        """🪙 Cara ou coroa! (cara/coroa)"""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        escolha = escolha.lower()
        if escolha not in ["cara", "coroa"]:
            await ctx.send(embed=self.embed_padrao(
                "❌ Escolha Inválida",
                "Escolha entre **cara** ou **coroa**!\nEx: `!moeda 100 cara`~ 🌸",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        
        resultado = random.choice(["cara", "coroa"])
        ganhou = escolha == resultado
        
        emoji_resultado = "🌸" if resultado == "cara" else "🍃"
        
        if ganhou:
            ganho = valor * 2
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
            embed = self.embed_padrao(
                f"🪙 {emoji_resultado} {resultado.upper()}!",
                f"Você escolheu **{escolha}** e caiu **{resultado}**!\n\n"
                f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}**\n\n"
                f"*{random.choice(config.FRASES_VITORIA)}*",
                config.COR_SUCESSO
            )
        else:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            embed = self.embed_padrao(
                f"🪙 {emoji_resultado} {resultado.upper()}!",
                f"Você escolheu **{escolha}** mas caiu **{resultado}**...\n\n"
                f"Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**\n\n"
                f"*{random.choice(config.FRASES_DERROTA)}*",
                config.COR_ERRO
            )
        
        await ctx.send(embed=embed)

    # ── 🎲 DADO ───────────────────────────────────────────────

    @commands.command(name="dado", aliases=["dice", "rolar"])
    async def dado(self, ctx, valor: int, numero: int):
        """🎲 Aposte em qual número vai cair (1-6). Ganhe 5x!"""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        if not 1 <= numero <= 6:
            await ctx.send(embed=self.embed_padrao(
                "❌ Número Inválido",
                "Escolha um número entre **1** e **6**!\nEx: `!dado 100 3`~ 🌸",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        
        resultado = random.randint(1, 6)
        dados_visuais = ["", "⚀", "⚁", "⚂", "⚃", "⚄", "⚅"]
        ganhou = numero == resultado
        
        if ganhou:
            ganho = valor * config.MULTIPLICADOR_DADO
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
            embed = self.embed_padrao(
                f"🎲 {dados_visuais[resultado]} Acertou!",
                f"Você escolheu **{numero}** e saiu **{resultado}**!\n\n"
                f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}** ({config.MULTIPLICADOR_DADO}x)\n\n"
                f"*{random.choice(config.FRASES_VITORIA)}*",
                config.COR_SUCESSO
            )
        else:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            embed = self.embed_padrao(
                f"🎲 {dados_visuais[resultado]} Errou!",
                f"Você escolheu **{numero}** mas saiu **{resultado}**...\n\n"
                f"Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**\n\n"
                f"*{random.choice(config.FRASES_DERROTA)}*",
                config.COR_ERRO
            )
        
        await ctx.send(embed=embed)

    # ── 🔢 ADIVINHE O NÚMERO ──────────────────────────────────

    @commands.command(name="adivinhe", aliases=["guess", "numero"])
    async def adivinhe(self, ctx, valor: int):
        """🔢 Adivinhe o número de 1 a 10! (3 tentativas, 8x)"""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        if str(ctx.author.id) in self.jogos_ativos:
            await ctx.send(embed=self.embed_padrao(
                "⚠️ Jogo em Andamento",
                "Você já tem um jogo ativo! Termine-o primeiro~ 🌸",
                config.COR_AVISO
            ))
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        
        numero_secreto = random.randint(1, 10)
        tentativas = config.TENTATIVAS_ADIVINHE
        self.jogos_ativos[str(ctx.author.id)] = True
        
        embed = self.embed_padrao(
            "🔢 Adivinhe o Número!",
            f"Sayuri escolheu um número de **1 a 10**...\n\n"
            f"Você tem **{tentativas} tentativas**! Responda com o número!\n"
            f"Prêmio: {config.MULTIPLICADOR_ADIVINHE}x = {config.MOEDA_EMOJI} **{valor * config.MULTIPLICADOR_ADIVINHE:,}**"
        )
        await ctx.send(embed=embed)
        
        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel and m.content.isdigit()
        
        for tentativa in range(1, tentativas + 1):
            try:
                msg = await self.bot.wait_for("message", check=check, timeout=30.0)
                palpite = int(msg.content)
                
                if not 1 <= palpite <= 10:
                    await ctx.send(embed=self.embed_padrao(
                        "❌ Fora do Intervalo",
                        "Diga um número entre 1 e 10!",
                        config.COR_AVISO
                    ))
                    continue
                
                if palpite == numero_secreto:
                    ganho = valor * config.MULTIPLICADOR_ADIVINHE
                    await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
                    await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
                    
                    embed = self.embed_padrao(
                        f"🎉 Acertou na {tentativa}ª tentativa!",
                        f"Era o **{numero_secreto}**! Incrível!!\n\n"
                        f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}** ({config.MULTIPLICADOR_ADIVINHE}x)\n\n"
                        f"*{random.choice(config.FRASES_VITORIA)}*",
                        config.COR_SUCESSO
                    )
                    await ctx.send(embed=embed)
                    break
                else:
                    dica = "maior" if numero_secreto > palpite else "menor"
                    restam = tentativas - tentativa
                    
                    if restam > 0:
                        await ctx.send(embed=self.embed_padrao(
                            f"❌ Tentativa {tentativa}/{tentativas}",
                            f"O número é **{dica}** que {palpite}!\n"
                            f"Restam **{restam}** tentativas~ 🌸",
                            config.COR_AVISO
                        ))
                    else:
                        await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
                        embed = self.embed_padrao(
                            "💔 Sem Tentativas!",
                            f"O número era **{numero_secreto}**...\n\n"
                            f"Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**\n\n"
                            f"*{random.choice(config.FRASES_DERROTA)}*",
                            config.COR_ERRO
                        )
                        await ctx.send(embed=embed)
            
            except asyncio.TimeoutError:
                await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
                await ctx.send(embed=self.embed_padrao(
                    "⏰ Tempo Esgotado!",
                    f"O número era **{numero_secreto}**...\nSayuri esperou, mas você demorou demais~ 🌸",
                    config.COR_ERRO
                ))
                break
        
        self.jogos_ativos.pop(str(ctx.author.id), None)

    # ── 🐎 CORRIDA DE CAVALOS ─────────────────────────────────

    @commands.command(name="corrida", aliases=["race", "cavalo"])
    async def corrida(self, ctx, valor: int, numero_cavalo: int):
        """🐎 Aposte em um cavalo (1-5)! Ganhe 4x se ganhar!"""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        if not 1 <= numero_cavalo <= 5:
            await ctx.send(embed=self.embed_padrao(
                "❌ Cavalo Inválido",
                "Escolha um cavalo entre **1** e **5**!\nEx: `!corrida 100 3`~ 🌸",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        
        cavalos = config.CAVALOS_NOMES
        posicoes = [0] * 5
        meta = 10
        
        # Mensagem inicial
        def montar_pista():
            linhas = []
            for i, (nome, pos) in enumerate(zip(cavalos, posicoes), 1):
                destaque = "**" if i == numero_cavalo else ""
                trilha = "🌿" * pos + "🐎" + "▫️" * (meta - pos)
                linhas.append(f"{destaque}[{i}]{destaque} {trilha} | {nome}")
            return "\n".join(linhas)
        
        msg = await ctx.send(embed=self.embed_padrao(
            "🐎 Corrida Começando!",
            f"Você apostou no cavalo **{numero_cavalo}**: {cavalos[numero_cavalo-1]}\n\n"
            f"{montar_pista()}\n\n*Sayuri agita o lenço animada!* 🎀",
        ))
        
        vencedor = None
        while not vencedor:
            await asyncio.sleep(1.0)
            
            for i in range(5):
                posicoes[i] = min(meta, posicoes[i] + random.randint(0, 2))
                if posicoes[i] >= meta and not vencedor:
                    vencedor = i + 1
            
            await msg.edit(embed=self.embed_padrao(
                "🐎 Correndo...",
                f"Cavalo apostado: **{numero_cavalo}** - {cavalos[numero_cavalo-1]}\n\n"
                f"{montar_pista()}"
            ))
        
        ganhou = vencedor == numero_cavalo
        
        if ganhou:
            ganho = valor * config.CORRIDA_MULTIPLICADOR
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
            embed = self.embed_padrao(
                f"🏆 Cavalo {vencedor} Venceu! ({cavalos[vencedor-1]})",
                f"{montar_pista()}\n\n"
                f"Seu cavalo venceu! 🎉\nGanhou: {config.MOEDA_EMOJI} **+{ganho:,}**\n\n"
                f"*{random.choice(config.FRASES_VITORIA)}*",
                config.COR_SUCESSO
            )
        else:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            embed = self.embed_padrao(
                f"🏁 Cavalo {vencedor} Venceu! ({cavalos[vencedor-1]})",
                f"{montar_pista()}\n\n"
                f"Seu cavalo perdeu... 💔\nPerdeu: {config.MOEDA_EMOJI} **-{valor:,}**\n\n"
                f"*{random.choice(config.FRASES_DERROTA)}*",
                config.COR_ERRO
            )
        
        await msg.edit(embed=embed)

    # ── 🎡 ROLETA ─────────────────────────────────────────────

    @commands.command(name="roleta", aliases=["roulette"])
    async def roleta(self, ctx, valor: int, aposta: str):
        """🎡 Roleta! Aposte em vermelho/preto, par/ímpar ou número (0-36)."""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        aposta = aposta.lower()
        opcoes_validas = ["vermelho", "preto", "par", "impar", "ímpar", "verde"] + [str(i) for i in range(37)]
        
        if aposta not in opcoes_validas:
            await ctx.send(embed=self.embed_padrao(
                "❌ Aposta Inválida",
                "Opções válidas:\n"
                "• `vermelho` ou `preto` (2x)\n"
                "• `par` ou `impar` (2x)\n"
                "• `0` a `36` (número exato = 35x)\n"
                "Ex: `!roleta 100 vermelho`~ 🌸",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        
        # Números vermelhos na roleta europeia
        numeros_vermelhos = {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}
        
        numero = random.randint(0, 36)
        eh_vermelho = numero in numeros_vermelhos
        eh_preto = not eh_vermelho and numero != 0
        eh_par = numero % 2 == 0 and numero != 0
        eh_impar = numero % 2 != 0
        
        cor_numero = "🔴" if eh_vermelho else ("⚫" if eh_preto else "🟢")
        
        ganhou = False
        multiplicador = 0
        
        if aposta == "vermelho" and eh_vermelho:
            ganhou = True; multiplicador = 2
        elif aposta == "preto" and eh_preto:
            ganhou = True; multiplicador = 2
        elif aposta == "par" and eh_par:
            ganhou = True; multiplicador = 2
        elif aposta in ["impar", "ímpar"] and eh_impar:
            ganhou = True; multiplicador = 2
        elif aposta.isdigit() and int(aposta) == numero:
            ganhou = True; multiplicador = 35
            await db.desbloquear_conquista(str(ctx.author.id), str(ctx.guild.id), "certeiro")
        
        if ganhou:
            ganho = valor * multiplicador
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
            embed = self.embed_padrao(
                f"🎡 Roleta — {cor_numero} **{numero}**!",
                f"Sua aposta: **{aposta}** | Resultado: {cor_numero} **{numero}**\n\n"
                f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}** ({multiplicador}x)\n\n"
                f"*{random.choice(config.FRASES_VITORIA)}*",
                config.COR_SUCESSO
            )
        else:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            embed = self.embed_padrao(
                f"🎡 Roleta — {cor_numero} **{numero}**!",
                f"Sua aposta: **{aposta}** | Resultado: {cor_numero} **{numero}**\n\n"
                f"Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**\n\n"
                f"*{random.choice(config.FRASES_DERROTA)}*",
                config.COR_ERRO
            )
        
        await ctx.send(embed=embed)

    # ── 🃏 BLACKJACK ──────────────────────────────────────────

    @commands.command(name="blackjack", aliases=["bj", "21"])
    async def blackjack(self, ctx, valor: int):
        """🃏 Jogue Blackjack contra Sayuri! (hit/stand/double)"""
        if not await self.verificar_aposta(ctx, valor):
            return
        
        if str(ctx.author.id) in self.jogos_ativos:
            await ctx.send(embed=self.embed_padrao(
                "⚠️ Jogo em Andamento", "Termine seu jogo atual primeiro~ 🌸", config.COR_AVISO
            ))
            return
        
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        self.jogos_ativos[str(ctx.author.id)] = True
        
        # Baralho
        naipes = ["♠️", "♥️", "♦️", "♣️"]
        valores_cartas = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
        baralho = [(v, n) for v in valores_cartas for n in naipes]
        random.shuffle(baralho)
        
        def valor_carta(carta):
            v = carta[0]
            if v in ["J", "Q", "K"]: return 10
            if v == "A": return 11
            return int(v)
        
        def valor_mao(mao):
            total = sum(valor_carta(c) for c in mao)
            ases = sum(1 for c in mao if c[0] == "A")
            while total > 21 and ases:
                total -= 10; ases -= 1
            return total
        
        def mostrar_mao(mao):
            return " ".join(f"`{v}{n}`" for v, n in mao)
        
        # Distribuir cartas iniciais
        mao_jogador = [baralho.pop(), baralho.pop()]
        mao_dealer = [baralho.pop(), baralho.pop()]
        
        def criar_embed_jogo(mostrar_dealer_completo=False):
            dealer_str = mostrar_mao(mao_dealer) if mostrar_dealer_completo else f"`{mao_dealer[0][0]}{mao_dealer[0][1]}` `??`"
            dealer_val = valor_mao(mao_dealer) if mostrar_dealer_completo else "?"
            
            embed = self.embed_padrao(
                "🃏 Blackjack",
                f"**Dealer:** {dealer_str} | Valor: **{dealer_val}**\n"
                f"**Você:** {mostrar_mao(mao_jogador)} | Valor: **{valor_mao(mao_jogador)}**\n\n"
                f"💰 Aposta: {config.MOEDA_EMOJI} **{valor:,}**\n\n"
                f"Responda com: `hit` (pedir carta), `stand` (parar) ou `double` (dobrar)~ 🌸"
            )
            return embed
        
        msg = await ctx.send(embed=criar_embed_jogo())
        
        # Verificar blackjack natural
        if valor_mao(mao_jogador) == 21:
            ganho = int(valor * 2.5)
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
            embed = criar_embed_jogo(True)
            embed.add_field(name="🎉 BLACKJACK NATURAL!", value=f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}** (2.5x)!", inline=False)
            embed.color = config.COR_SUCESSO
            await msg.edit(embed=embed)
            self.jogos_ativos.pop(str(ctx.author.id), None)
            return
        
        def check_bj(m):
            return (m.author == ctx.author and m.channel == ctx.channel and 
                    m.content.lower() in ["hit", "stand", "double"])
        
        dobrou = False
        jogo_ativo = True
        
        while jogo_ativo and valor_mao(mao_jogador) < 21:
            try:
                resposta = await self.bot.wait_for("message", check=check_bj, timeout=config.BJ_TIMEOUT)
                acao = resposta.content.lower()
                
                if acao == "hit":
                    mao_jogador.append(baralho.pop())
                    if valor_mao(mao_jogador) > 21:
                        break
                    await msg.edit(embed=criar_embed_jogo())
                
                elif acao == "stand":
                    jogo_ativo = False
                
                elif acao == "double":
                    usuario = await db.get_usuario(str(ctx.author.id), str(ctx.guild.id))
                    if usuario["saldo"] >= valor:
                        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
                        valor *= 2
                        dobrou = True
                        mao_jogador.append(baralho.pop())
                        jogo_ativo = False
                    else:
                        await ctx.send("Saldo insuficiente para dobrar! Sayuri aponta~ 🌸")
            
            except asyncio.TimeoutError:
                await ctx.send(embed=self.embed_padrao(
                    "⏰ Timeout!", "Sayuri esperou, mas você não respondeu... a aposta foi perdida~ 🌸", config.COR_ERRO
                ))
                await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
                self.jogos_ativos.pop(str(ctx.author.id), None)
                return
        
        # Vez do dealer
        while valor_mao(mao_dealer) < config.BJ_DEALER_MINIMO:
            mao_dealer.append(baralho.pop())
        
        pv = valor_mao(mao_jogador)
        pd = valor_mao(mao_dealer)
        
        embed = criar_embed_jogo(True)
        
        if pv > 21:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            embed.add_field(name="💥 Estourou!", value=f"Você passou de 21! Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**", inline=False)
            embed.color = config.COR_ERRO
        elif pd > 21 or pv > pd:
            ganho = valor * 2
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), ganho)
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), True, valor)
            embed.add_field(name="🎉 Você Ganhou!", value=f"Ganhou: {config.MOEDA_EMOJI} **+{ganho:,}**\n*{random.choice(config.FRASES_VITORIA)}*", inline=False)
            embed.color = config.COR_SUCESSO
        elif pv == pd:
            await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), valor)
            embed.add_field(name="🤝 Empate!", value=f"Sua aposta foi devolvida: {config.MOEDA_EMOJI} **{valor:,}**", inline=False)
            embed.color = config.COR_AVISO
        else:
            await self.registrar_resultado(str(ctx.author.id), str(ctx.guild.id), False, valor)
            embed.add_field(name="💔 Dealer Ganhou!", value=f"Perdeu: {config.MOEDA_EMOJI} **-{valor:,}**\n*{random.choice(config.FRASES_DERROTA)}*", inline=False)
            embed.color = config.COR_ERRO
        
        await msg.edit(embed=embed)
        self.jogos_ativos.pop(str(ctx.author.id), None)

    # ── 🎮 DUELO 1v1 ──────────────────────────────────────────

    @commands.command(name="duelo", aliases=["duel", "vs"])
    async def duelo(self, ctx, adversario: discord.Member, valor: int):
        """⚔️ Desafie outro jogador para um duelo de apostas!"""
        if adversario.bot or adversario.id == ctx.author.id:
            await ctx.send(embed=self.embed_padrao(
                "❌ Desafio Inválido", "Você não pode duelar contra si mesmo ou bots~ 🌸", config.COR_ERRO
            ))
            return
        
        if not await self.verificar_aposta(ctx, valor):
            return
        
        adv_usuario = await db.get_usuario(str(adversario.id), str(ctx.guild.id))
        if adv_usuario["saldo"] < valor:
            await ctx.send(embed=self.embed_padrao(
                "❌ Oponente Sem Saldo",
                f"**{adversario.display_name}** não tem {config.MOEDA_EMOJI} suficientes para este duelo!",
                config.COR_ERRO
            ))
            return
        
        embed = self.embed_padrao(
            "⚔️ Desafio de Duelo!",
            f"**{ctx.author.display_name}** desafia **{adversario.mention}** para um duelo!\n\n"
            f"💰 Valor em jogo: {config.MOEDA_EMOJI} **{valor:,}** cada\n\n"
            f"*{adversario.display_name}, responda com `aceitar` ou `recusar` em 30 segundos!*\n\n"
            f"Sayuri aguarda ansiosa... 🌸",
            config.COR_AVISO
        )
        await ctx.send(embed=embed)
        
        def check_aceitar(m):
            return (m.author == adversario and m.channel == ctx.channel and 
                    m.content.lower() in ["aceitar", "recusar"])
        
        try:
            resposta = await self.bot.wait_for("message", check=check_aceitar, timeout=30.0)
        except asyncio.TimeoutError:
            await ctx.send(embed=self.embed_padrao(
                "⏰ Sem Resposta",
                f"**{adversario.display_name}** não respondeu o desafio~ 🌸",
                config.COR_AVISO
            ))
            return
        
        if resposta.content.lower() == "recusar":
            await ctx.send(embed=self.embed_padrao(
                "🚫 Desafio Recusado",
                f"**{adversario.display_name}** recusou o duelo~ 🌸",
                config.COR_AVISO
            ))
            return
        
        # Duelo acontece!
        await db.atualizar_saldo(str(ctx.author.id), str(ctx.guild.id), -valor)
        await db.atualizar_saldo(str(adversario.id), str(ctx.guild.id), -valor)
        
        vencedor = random.choice([ctx.author, adversario])
        perdedor = adversario if vencedor == ctx.author else ctx.author
        
        ganho = valor * 2
        await db.atualizar_saldo(str(vencedor.id), str(ctx.guild.id), ganho)
        await self.registrar_resultado(str(vencedor.id), str(ctx.guild.id), True, valor)
        await self.registrar_resultado(str(perdedor.id), str(ctx.guild.id), False, valor)
        
        embed = self.embed_padrao(
            "⚔️ Duelo Concluído!",
            f"🗡️ **{ctx.author.display_name}** vs **{adversario.display_name}**\n\n"
            f"🏆 **{vencedor.display_name}** venceu e levou {config.MOEDA_EMOJI} **{ganho:,}**!\n\n"
            f"*Sayuri aplaude o vencedor com admiração~ 🌸*",
            config.COR_SUCESSO
        )
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Apostas(bot))