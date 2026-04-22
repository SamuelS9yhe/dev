"""
╔══════════════════════════════════════════════════════════════╗
║              SAYURI BOT — ARQUIVO PRINCIPAL                  ║
║   Execute este arquivo para iniciar o bot: python main.py    ║
╚══════════════════════════════════════════════════════════════╝
"""

import discord
from discord.ext import commands
import asyncio
import os
import sys
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Importar configurações
import config
from database import db

# ── CONFIGURAÇÃO DO BOT ───────────────────────────────────────

# Intents necessários
intents = discord.Intents.default()
intents.message_content = True    # Necessário para ler mensagens
intents.members = True            # Necessário para eventos de membros
intents.presences = True          # Necessário para status de membros

# Criação do bot com prefixo dinâmico
async def get_prefix(bot, message):
    """Prefixo dinâmico por servidor."""
    if message.guild:
        try:
            guild_config = await db.get_config_guild(str(message.guild.id))
            return guild_config.get("prefix", config.BOT_PREFIX)
        except Exception:
            pass
    return config.BOT_PREFIX


# Instância do bot
bot = commands.Bot(
    command_prefix=get_prefix,
    intents=intents,
    help_command=None,  # Desabilitar o help padrão (usamos o nosso personalizado)
    case_insensitive=True  # Comandos não são case-sensitive
)

# Lista de Cogs para carregar
COGS = [
    "cogs.economia",
    "cogs.apostas",
    "cogs.jogos",
    "cogs.perfil",
    "cogs.social",
    "cogs.admin",
    "cogs.ranking",
    "cogs.personalidade",
]


# ── EVENTOS ───────────────────────────────────────────────────

@bot.event
async def on_ready():
    """Executado quando o bot está pronto e conectado."""
    print("=" * 50)
    print(f"🌸 {config.BOT_NAME} está online!")
    print(f"📖 Usuário: {bot.user.name}#{bot.user.discriminator}")
    print(f"🆔 ID: {bot.user.id}")
    print(f"🌐 Servidores: {len(bot.guilds)}")
    print(f"👥 Usuários: {sum(g.member_count for g in bot.guilds)}")
    print("=" * 50)
    
    # Status do bot
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name=config.BOT_STATUS
        )
    )


@bot.event
async def on_command_error(ctx, error):
    """Tratamento global de erros de comandos."""
    
    # Ignorar erros de comando não encontrado (tratados pelo personalidade.py)
    if isinstance(error, commands.CommandNotFound):
        return
    
    # Argumento faltando
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(embed=discord.Embed(
            title="❌ Argumento Faltando",
            description=f"Você esqueceu de informar: **{error.param.name}**\n\n"
                        f"Use `{config.BOT_PREFIX}ajuda` para ver como usar o comando~ 🌸",
            color=config.COR_ERRO
        ))
        return
    
    # Tipo de argumento errado
    if isinstance(error, commands.BadArgument):
        await ctx.send(embed=discord.Embed(
            title="❌ Argumento Inválido",
            description=f"Você digitou um valor inválido!\n\n"
                        f"Use `{config.BOT_PREFIX}ajuda` para ver o formato correto~ 🌸",
            color=config.COR_ERRO
        ))
        return
    
    # Cooldown ativo
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(embed=discord.Embed(
            title="⏰ Calma!",
            description=f"Este comando está em cooldown!\n\n"
                        f"Tente novamente em **{error.retry_after:.1f}s**~ 🌸",
            color=config.COR_AVISO
        ))
        return
    
    # Membro não encontrado
    if isinstance(error, commands.MemberNotFound):
        await ctx.send(embed=discord.Embed(
            title="❌ Membro Não Encontrado",
            description=f"Não encontrei esse membro no servidor...\n"
                        f"Sayuri procurou por todos os lados~ 🌸",
            color=config.COR_ERRO
        ))
        return
    
    # Sem permissão
    if isinstance(error, commands.MissingPermissions):
        await ctx.send(embed=discord.Embed(
            title="🚫 Sem Permissão",
            description=f"Você não tem permissão para usar este comando!\n"
                        f"*Sayuri aponta para a placa de 'Acesso Restrito'~ 🌸*",
            color=config.COR_ERRO
        ))
        return
    
    # Outros erros — logar no console
    print(f"[ERRO] Comando: {ctx.command} | Erro: {error}")


@bot.event
async def on_guild_join(guild: discord.Guild):
    """Executado quando o bot entra em um novo servidor."""
    print(f"✅ Entrou no servidor: {guild.name} (ID: {guild.id})")
    
    # Inicializar loja padrão
    await db.inicializar_loja_padrao(str(guild.id))
    
    # Tentar enviar mensagem de boas-vindas
    canal = guild.system_channel or next(
        (c for c in guild.text_channels if c.permissions_for(guild.me).send_messages), 
        None
    )
    
    if canal:
        embed = discord.Embed(
            title=f"🌸 Olá! Eu sou {config.BOT_NAME}~",
            description=(
                f"*Sayuri entra no servidor com um sorriso tímido...*\n\n"
                f"Obrigada por me convidar para o **{guild.name}**! 💕\n\n"
                f"Sou um bot com **sistema de economia, apostas, jogos e muito mais**!\n\n"
                f"Use `{config.BOT_PREFIX}ajuda` para ver todos os comandos~ 🌸\n\n"
                f"**Para configurar:**\n"
                f"• `{config.BOT_PREFIX}setcanal boasvindas #canal` — Canal de boas-vindas\n"
                f"• `{config.BOT_PREFIX}setcanal logs #canal` — Canal de logs\n"
                f"• `{config.BOT_PREFIX}setprefix [prefixo]` — Mudar prefixo"
            ),
            color=config.COR_PRIMARIA
        )
        embed.set_footer(text=f"🌸 {config.BOT_NAME} • Clube da Literatura")
        
        try:
            await canal.send(embed=embed)
        except Exception:
            pass


@bot.event
async def on_guild_remove(guild: discord.Guild):
    """Executado quando o bot sai de um servidor."""
    print(f"❌ Saiu do servidor: {guild.name} (ID: {guild.id})")


# ── INICIALIZAÇÃO ─────────────────────────────────────────────

async def main():
    """Função principal de inicialização."""
    
    # Criar pasta do banco de dados se não existir
    os.makedirs("database", exist_ok=True)
    
    # Inicializar banco de dados
    await db.inicializar_db()
    
    # Carregar todos os Cogs
    print("\n📦 Carregando módulos...")
    for cog in COGS:
        try:
            await bot.load_extension(cog)
            print(f"  ✅ {cog}")
        except Exception as e:
            print(f"  ❌ {cog}: {e}")
    
    print("\n🚀 Iniciando bot...\n")
    
    # Verificar token
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("❌ ERRO: Token não encontrado!")
        print("   Crie um arquivo .env com: DISCORD_TOKEN=seu_token_aqui")
        sys.exit(1)
    
    # Iniciar bot
    try:
        await bot.start(token)
    except discord.LoginFailure:
        print("❌ ERRO: Token inválido! Verifique seu .env")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERRO ao iniciar: {e}")
        sys.exit(1)


# ── PONTO DE ENTRADA ──────────────────────────────────────────

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n🌸 {config.BOT_NAME} foi desligada. Até logo~ 💕")