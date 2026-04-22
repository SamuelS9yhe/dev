"""
╔══════════════════════════════════════════════════════════════╗
║              COMANDOS DE ADMINISTRAÇÃO 🔧                    ║
║   addmoedas, resetar, setcanal, blacklist, stats             ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db


class Admin(commands.Cog):
    """Comandos exclusivos para administradores."""

    def __init__(self, bot):
        self.bot = bot

    def embed_padrao(self, titulo: str, descricao: str, cor=None) -> discord.Embed:
        embed = discord.Embed(title=titulo, descricao=descricao, color=cor or config.COR_PRIMARIA)
        embed.set_footer(
            text=f"🌸 {config.BOT_NAME} • Clube da Literatura",
            icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None
        )
        embed.timestamp = discord.utils.utcnow()
        return embed

    def _embed(self, titulo: str, descricao: str, cor=None) -> discord.Embed:
        e = discord.Embed(title=titulo, description=descricao, color=cor or config.COR_PRIMARIA)
        e.set_footer(text=f"🌸 {config.BOT_NAME} • Clube da Literatura")
        e.timestamp = discord.utils.utcnow()
        return e

    def verificar_admin(self, ctx) -> bool:
        """Verifica se o usuário tem permissão de admin."""
        return (ctx.author.guild_permissions.administrator or 
                ctx.author.guild_permissions.manage_guild)

    # ── !addmoedas ────────────────────────────────────────────

    @commands.command(name="addmoedas", aliases=["addcoins", "darmoedas", "darcoins"])
    @commands.has_permissions(administrator=True)
    async def addmoedas(self, ctx, membro: discord.Member, valor: int):
        """[ADMIN] Adiciona Pétalas a um usuário."""
        await db.atualizar_saldo(str(membro.id), str(ctx.guild.id), valor)
        usuario = await db.get_usuario(str(membro.id), str(ctx.guild.id))
        
        await ctx.send(embed=self._embed(
            "✅ Moedas Adicionadas",
            f"**{membro.display_name}** recebeu {config.MOEDA_EMOJI} **+{valor:,}** {config.MOEDA_NOME}!\n"
            f"Saldo atual: {config.MOEDA_EMOJI} **{usuario['saldo']:,}**",
            config.COR_SUCESSO
        ))

    # ── !removermoedas ────────────────────────────────────────

    @commands.command(name="removermoedas", aliases=["removecoins", "tirarmoedas"])
    @commands.has_permissions(administrator=True)
    async def removermoedas(self, ctx, membro: discord.Member, valor: int):
        """[ADMIN] Remove Pétalas de um usuário."""
        await db.atualizar_saldo(str(membro.id), str(ctx.guild.id), -valor)
        usuario = await db.get_usuario(str(membro.id), str(ctx.guild.id))
        
        await ctx.send(embed=self._embed(
            "✅ Moedas Removidas",
            f"**{valor:,}** {config.MOEDA_EMOJI} foram removidas de **{membro.display_name}**.\n"
            f"Saldo atual: {config.MOEDA_EMOJI} **{usuario['saldo']:,}**",
            config.COR_AVISO
        ))

    # ── !resetaruser ──────────────────────────────────────────

    @commands.command(name="resetaruser", aliases=["resetuser", "resetar"])
    @commands.has_permissions(administrator=True)
    async def resetaruser(self, ctx, membro: discord.Member):
        """[ADMIN] Reseta todos os dados de um usuário."""
        import aiosqlite
        async with aiosqlite.connect("database/sayuri.db") as db_conn:
            await db_conn.execute(
                "DELETE FROM usuarios WHERE user_id = ? AND guild_id = ?",
                (str(membro.id), str(ctx.guild.id))
            )
            await db_conn.execute(
                "DELETE FROM inventario WHERE user_id = ? AND guild_id = ?",
                (str(membro.id), str(ctx.guild.id))
            )
            await db_conn.execute(
                "DELETE FROM conquistas WHERE user_id = ? AND guild_id = ?",
                (str(membro.id), str(ctx.guild.id))
            )
            await db_conn.execute(
                "DELETE FROM poemas WHERE user_id = ? AND guild_id = ?",
                (str(membro.id), str(ctx.guild.id))
            )
            await db_conn.commit()
        
        await ctx.send(embed=self._embed(
            "🔄 Usuário Resetado",
            f"Todos os dados de **{membro.display_name}** foram apagados.\n"
            f"*Como uma página em branco... 📖*",
            config.COR_AVISO
        ))

    # ── !setprefix ────────────────────────────────────────────

    @commands.command(name="setprefix", aliases=["prefix", "prefixo"])
    @commands.has_permissions(administrator=True)
    async def setprefix(self, ctx, prefixo: str):
        """[ADMIN] Muda o prefixo do bot neste servidor."""
        if len(prefixo) > 5:
            await ctx.send(embed=self._embed(
                "❌ Prefixo Muito Longo",
                "O prefixo não pode ter mais de 5 caracteres!",
                config.COR_ERRO
            ))
            return
        
        await db.atualizar_config_guild(str(ctx.guild.id), "prefix", prefixo)
        
        await ctx.send(embed=self._embed(
            "✅ Prefixo Atualizado",
            f"O novo prefixo é: **`{prefixo}`**\n\n"
            f"Exemplo: **`{prefixo}saldo`**\n\n"
            f"*Sayuri anotou com cuidado~ 🌸*",
            config.COR_SUCESSO
        ))

    # ── !setcanal ─────────────────────────────────────────────

    @commands.command(name="setcanal", aliases=["setchannel", "configurarcanal"])
    @commands.has_permissions(administrator=True)
    async def setcanal(self, ctx, tipo: str, canal: discord.TextChannel = None):
        """[ADMIN] Define canais especiais. Tipos: boasvindas, logs"""
        canal_alvo = canal or ctx.channel
        tipos_validos = {"boasvindas": "canal_boas_vindas", "logs": "canal_logs"}
        
        if tipo.lower() not in tipos_validos:
            await ctx.send(embed=self._embed(
                "❌ Tipo Inválido",
                f"Tipos disponíveis: **boasvindas**, **logs**\n"
                f"Ex: `!setcanal boasvindas #boas-vindas`",
                config.COR_ERRO
            ))
            return
        
        campo = tipos_validos[tipo.lower()]
        await db.atualizar_config_guild(str(ctx.guild.id), campo, str(canal_alvo.id))
        
        await ctx.send(embed=self._embed(
            "✅ Canal Configurado",
            f"Canal de **{tipo}** definido para {canal_alvo.mention}~ 🌸",
            config.COR_SUCESSO
        ))

    # ── !boasvindas ───────────────────────────────────────────

    @commands.command(name="boasvindas", aliases=["welcome", "setwelcome"])
    @commands.has_permissions(administrator=True)
    async def boasvindas(self, ctx, *, mensagem: str):
        """[ADMIN] Define a mensagem de boas-vindas. Use {user} para mencionar o novo membro."""
        await db.atualizar_config_guild(str(ctx.guild.id), "mensagem_boas_vindas", mensagem)
        
        preview = mensagem.replace("{user}", ctx.author.mention)
        
        await ctx.send(embed=self._embed(
            "✅ Mensagem de Boas-Vindas Definida",
            f"**Preview:**\n{preview}\n\n"
            f"Use `{config.BOT_PREFIX}setcanal boasvindas #canal` para definir o canal!",
            config.COR_SUCESSO
        ))

    # ── !additem ──────────────────────────────────────────────

    @commands.command(name="additem", aliases=["adicionaritem", "novoitem"])
    @commands.has_permissions(administrator=True)
    async def additem(self, ctx, nome: str, preco: int, tipo: str, *, descricao: str):
        """[ADMIN] Adiciona um item à loja. Tipos: titulo, moldura, boost, colecao, cor"""
        tipos_validos = ["titulo", "moldura", "boost", "colecao", "cor", "especial"]
        
        if tipo.lower() not in tipos_validos:
            await ctx.send(embed=self._embed(
                "❌ Tipo Inválido",
                f"Tipos válidos: {', '.join(tipos_validos)}",
                config.COR_ERRO
            ))
            return
        
        await db.adicionar_item_loja(str(ctx.guild.id), nome, preco, descricao, tipo)
        
        await ctx.send(embed=self._embed(
            "✅ Item Adicionado à Loja",
            f"**{nome}** foi adicionado!\n"
            f"💰 Preço: {preco:,} {config.MOEDA_EMOJI}\n"
            f"🏷️ Tipo: {tipo}\n"
            f"📝 Descrição: {descricao}",
            config.COR_SUCESSO
        ))

    # ── !blacklist ────────────────────────────────────────────

    @commands.command(name="blacklist", aliases=["banir_bot", "bloquear"])
    @commands.has_permissions(administrator=True)
    async def blacklist(self, ctx, membro: discord.Member):
        """[ADMIN] Adiciona/remove um usuário da blacklist do bot."""
        guild_config = await db.get_config_guild(str(ctx.guild.id))
        blacklist = json.loads(guild_config.get("blacklist", "[]"))
        
        user_id = str(membro.id)
        
        if user_id in blacklist:
            blacklist.remove(user_id)
            acao = "removido da"
            cor = config.COR_SUCESSO
        else:
            blacklist.append(user_id)
            acao = "adicionado à"
            cor = config.COR_AVISO
        
        await db.atualizar_config_guild(str(ctx.guild.id), "blacklist", json.dumps(blacklist))
        
        await ctx.send(embed=self._embed(
            "🚫 Blacklist Atualizada",
            f"**{membro.display_name}** foi {acao} blacklist do bot.",
            cor
        ))

    # ── !stats ────────────────────────────────────────────────

    @commands.command(name="stats", aliases=["botstats", "estatisticas"])
    @commands.has_permissions(administrator=True)
    async def stats(self, ctx):
        """[ADMIN] Estatísticas do bot no servidor."""
        import aiosqlite
        
        async with aiosqlite.connect("database/sayuri.db") as db_conn:
            async with db_conn.execute(
                "SELECT COUNT(*) FROM usuarios WHERE guild_id = ?",
                (str(ctx.guild.id),)
            ) as cur:
                total_usuarios = (await cur.fetchone())[0]
            
            async with db_conn.execute(
                "SELECT SUM(saldo) FROM usuarios WHERE guild_id = ?",
                (str(ctx.guild.id),)
            ) as cur:
                total_moedas = (await cur.fetchone())[0] or 0
            
            async with db_conn.execute(
                "SELECT COUNT(*) FROM conquistas WHERE guild_id = ?",
                (str(ctx.guild.id),)
            ) as cur:
                total_conquistas = (await cur.fetchone())[0]
            
            async with db_conn.execute(
                "SELECT COUNT(*) FROM poemas WHERE guild_id = ?",
                (str(ctx.guild.id),)
            ) as cur:
                total_poemas = (await cur.fetchone())[0]
        
        embed = self._embed(
            f"📊 Estatísticas — {ctx.guild.name}",
            f"*Sayuri analisa os dados do clube~ 📖*"
        )
        embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)
        embed.add_field(name="👥 Usuários Registrados", value=str(total_usuarios), inline=True)
        embed.add_field(name=f"{config.MOEDA_EMOJI} Total em Circulação", value=f"{total_moedas:,}", inline=True)
        embed.add_field(name="🏅 Conquistas Desbloqueadas", value=str(total_conquistas), inline=True)
        embed.add_field(name="📜 Poemas Escritos", value=str(total_poemas), inline=True)
        embed.add_field(name="🤖 Latência", value=f"{round(self.bot.latency * 1000)}ms", inline=True)
        embed.add_field(name="🌐 Servidores", value=str(len(self.bot.guilds)), inline=True)
        
        await ctx.send(embed=embed)

    # ── Tratamento de erros de permissão ──────────────────────

    @addmoedas.error
    @removermoedas.error
    @resetaruser.error
    @setprefix.error
    @setcanal.error
    @boasvindas.error
    @additem.error
    @blacklist.error
    @stats.error
    async def admin_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send(embed=self._embed(
                "🚫 Sem Permissão",
                "Você precisa ser **Administrador** para usar este comando!\n"
                "*Sayuri aponta para a placa de 'Acesso Restrito'~ 🌸*",
                config.COR_ERRO
            ))
        else:
            await ctx.send(embed=self._embed(
                "❌ Erro",
                f"Ocorreu um erro: {str(error)}\n*Sayuri franze a testa~ 🌸*",
                config.COR_ERRO
            ))


async def setup(bot):
    await bot.add_cog(Admin(bot))