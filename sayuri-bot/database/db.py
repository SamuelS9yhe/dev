"""
╔══════════════════════════════════════════════════════════════╗
║              GERENCIAMENTO DO BANCO DE DADOS                 ║
║   Todas as operações de banco de dados passam por aqui       ║
╚══════════════════════════════════════════════════════════════╝
"""

import aiosqlite
import sys
import os

# Adicionar o diretório pai ao path para importar config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# Caminho do banco de dados
DB_PATH = "database/sayuri.db"


async def inicializar_db():
    """Cria todas as tabelas necessárias se não existirem."""
    async with aiosqlite.connect(DB_PATH) as db:
        
        # ── Tabela de usuários ────────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                guild_id TEXT NOT NULL,
                saldo INTEGER DEFAULT 500,
                xp INTEGER DEFAULT 0,
                nivel INTEGER DEFAULT 1,
                ultimo_daily TEXT DEFAULT NULL,
                ultimo_work TEXT DEFAULT NULL,
                ultimo_roubo TEXT DEFAULT NULL,
                ultimo_pesca TEXT DEFAULT NULL,
                ultimo_minerar TEXT DEFAULT NULL,
                vitorias INTEGER DEFAULT 0,
                derrotas INTEGER DEFAULT 0,
                derrotas_seguidas INTEGER DEFAULT 0,
                parceiro_id TEXT DEFAULT NULL,
                biografia TEXT DEFAULT NULL,
                titulo TEXT DEFAULT NULL,
                total_apostado INTEGER DEFAULT 0,
                total_ganho INTEGER DEFAULT 0,
                UNIQUE(user_id, guild_id)
            )
        """)
        
        # ── Tabela de inventário ──────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                guild_id TEXT NOT NULL,
                item_nome TEXT NOT NULL,
                item_tipo TEXT NOT NULL,
                equipado INTEGER DEFAULT 0,
                data_compra TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # ── Tabela da loja ────────────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS loja (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id TEXT NOT NULL,
                nome TEXT NOT NULL,
                preco INTEGER NOT NULL,
                descricao TEXT,
                tipo TEXT NOT NULL,
                ativo INTEGER DEFAULT 1
            )
        """)
        
        # ── Tabela de conquistas ──────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS conquistas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                guild_id TEXT NOT NULL,
                conquista_nome TEXT NOT NULL,
                data_desbloqueio TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, guild_id, conquista_nome)
            )
        """)
        
        # ── Tabela de poemas ──────────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS poemas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                guild_id TEXT NOT NULL,
                conteudo TEXT NOT NULL,
                data TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # ── Tabela de configurações do servidor ───────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS config_guild (
                guild_id TEXT PRIMARY KEY,
                prefix TEXT DEFAULT '!',
                moeda_nome TEXT DEFAULT 'Pétalas',
                canal_boas_vindas TEXT DEFAULT NULL,
                canal_logs TEXT DEFAULT NULL,
                mensagem_boas_vindas TEXT DEFAULT NULL,
                blacklist TEXT DEFAULT '[]'
            )
        """)
        
        # ── Tabela de XP cooldown ─────────────────────────────────
        await db.execute("""
            CREATE TABLE IF NOT EXISTS xp_cooldown (
                user_id TEXT NOT NULL,
                guild_id TEXT NOT NULL,
                ultimo_xp TEXT DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, guild_id)
            )
        """)
        
        await db.commit()
    print("✅ Banco de dados inicializado com sucesso!")


# ── FUNÇÕES DE USUÁRIO ────────────────────────────────────────

async def registrar_usuario(user_id: str, guild_id: str):
    """Registra um novo usuário no banco de dados."""
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute(
                "INSERT OR IGNORE INTO usuarios (user_id, guild_id, saldo) VALUES (?, ?, ?)",
                (str(user_id), str(guild_id), config.MOEDA_INICIAL)
            )
            await db.commit()
        except Exception as e:
            print(f"Erro ao registrar usuário: {e}")


async def get_usuario(user_id: str, guild_id: str) -> dict | None:
    """Retorna os dados de um usuário."""
    await registrar_usuario(user_id, guild_id)
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM usuarios WHERE user_id = ? AND guild_id = ?",
            (str(user_id), str(guild_id))
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def atualizar_saldo(user_id: str, guild_id: str, valor: int):
    """Adiciona ou remove moedas do usuário."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE usuarios SET saldo = saldo + ? WHERE user_id = ? AND guild_id = ?",
            (valor, str(user_id), str(guild_id))
        )
        await db.commit()


async def definir_saldo(user_id: str, guild_id: str, valor: int):
    """Define o saldo exato do usuário."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE usuarios SET saldo = ? WHERE user_id = ? AND guild_id = ?",
            (valor, str(user_id), str(guild_id))
        )
        await db.commit()


async def atualizar_xp(user_id: str, guild_id: str, xp: int):
    """Adiciona XP ao usuário e verifica level up."""
    usuario = await get_usuario(user_id, guild_id)
    if not usuario:
        return None, False
    
    novo_xp = usuario["xp"] + xp
    nivel_atual = usuario["nivel"]
    xp_necessario = nivel_atual * config.NIVEL_MULTIPLICADOR
    
    levou_up = False
    novo_nivel = nivel_atual
    
    # Verificar level up
    while novo_xp >= novo_nivel * config.NIVEL_MULTIPLICADOR:
        novo_xp -= novo_nivel * config.NIVEL_MULTIPLICADOR
        novo_nivel += 1
        levou_up = True
    
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE usuarios SET xp = ?, nivel = ? WHERE user_id = ? AND guild_id = ?",
            (novo_xp, novo_nivel, str(user_id), str(guild_id))
        )
        await db.commit()
    
    return novo_nivel, levou_up


async def atualizar_campo(user_id: str, guild_id: str, campo: str, valor):
    """Atualiza um campo específico do usuário."""
    campos_permitidos = [
        "ultimo_daily", "ultimo_work", "ultimo_roubo", "ultimo_pesca",
        "ultimo_minerar", "vitorias", "derrotas", "derrotas_seguidas",
        "parceiro_id", "biografia", "titulo", "total_apostado", "total_ganho"
    ]
    if campo not in campos_permitidos:
        return
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"UPDATE usuarios SET {campo} = ? WHERE user_id = ? AND guild_id = ?",
            (valor, str(user_id), str(guild_id))
        )
        await db.commit()


# ── FUNÇÕES DE RANKING ────────────────────────────────────────

async def get_top_saldo(guild_id: str, limite: int = 10) -> list:
    """Retorna top usuários por saldo."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM usuarios WHERE guild_id = ? ORDER BY saldo DESC LIMIT ?",
            (str(guild_id), limite)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_top_nivel(guild_id: str, limite: int = 10) -> list:
    """Retorna top usuários por nível."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM usuarios WHERE guild_id = ? ORDER BY nivel DESC, xp DESC LIMIT ?",
            (str(guild_id), limite)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_top_apostadores(guild_id: str, limite: int = 10) -> list:
    """Retorna top apostadores por lucro total."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT *, (total_ganho - total_apostado) as lucro 
               FROM usuarios WHERE guild_id = ? 
               ORDER BY lucro DESC LIMIT ?""",
            (str(guild_id), limite)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_posicao_usuario(user_id: str, guild_id: str) -> dict:
    """Retorna a posição do usuário nos rankings."""
    async with aiosqlite.connect(DB_PATH) as db:
        # Posição por saldo
        async with db.execute(
            """SELECT COUNT(*) + 1 as pos FROM usuarios 
               WHERE guild_id = ? AND saldo > (
                   SELECT saldo FROM usuarios WHERE user_id = ? AND guild_id = ?
               )""",
            (str(guild_id), str(user_id), str(guild_id))
        ) as cursor:
            row = await cursor.fetchone()
            pos_saldo = row[0] if row else 0
        
        # Posição por nível
        async with db.execute(
            """SELECT COUNT(*) + 1 as pos FROM usuarios 
               WHERE guild_id = ? AND nivel > (
                   SELECT nivel FROM usuarios WHERE user_id = ? AND guild_id = ?
               )""",
            (str(guild_id), str(user_id), str(guild_id))
        ) as cursor:
            row = await cursor.fetchone()
            pos_nivel = row[0] if row else 0
    
    return {"saldo": pos_saldo, "nivel": pos_nivel}


# ── FUNÇÕES DE LOJA E INVENTÁRIO ─────────────────────────────

async def get_loja(guild_id: str) -> list:
    """Retorna itens da loja do servidor."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM loja WHERE guild_id = ? AND ativo = 1",
            (str(guild_id),)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def adicionar_item_loja(guild_id: str, nome: str, preco: int, descricao: str, tipo: str):
    """Adiciona um item à loja."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO loja (guild_id, nome, preco, descricao, tipo) VALUES (?, ?, ?, ?, ?)",
            (str(guild_id), nome, preco, descricao, tipo)
        )
        await db.commit()


async def comprar_item(user_id: str, guild_id: str, item_id: int) -> tuple[bool, str]:
    """Tenta comprar um item da loja. Retorna (sucesso, mensagem)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        
        # Verificar se item existe
        async with db.execute(
            "SELECT * FROM loja WHERE id = ? AND guild_id = ? AND ativo = 1",
            (item_id, str(guild_id))
        ) as cursor:
            item = await cursor.fetchone()
        
        if not item:
            return False, "Item não encontrado na loja!"
        
        item = dict(item)
        usuario = await get_usuario(user_id, guild_id)
        
        if usuario["saldo"] < item["preco"]:
            return False, f"Saldo insuficiente! Você precisa de {item['preco']} {config.MOEDA_EMOJI}"
        
        # Verificar se já possui
        async with db.execute(
            "SELECT id FROM inventario WHERE user_id = ? AND guild_id = ? AND item_nome = ?",
            (str(user_id), str(guild_id), item["nome"])
        ) as cursor:
            existente = await cursor.fetchone()
        
        if existente:
            return False, "Você já possui este item!"
        
        # Realizar compra
        await db.execute(
            "UPDATE usuarios SET saldo = saldo - ? WHERE user_id = ? AND guild_id = ?",
            (item["preco"], str(user_id), str(guild_id))
        )
        await db.execute(
            "INSERT INTO inventario (user_id, guild_id, item_nome, item_tipo) VALUES (?, ?, ?, ?)",
            (str(user_id), str(guild_id), item["nome"], item["tipo"])
        )
        await db.commit()
        return True, item["nome"]


async def get_inventario(user_id: str, guild_id: str) -> list:
    """Retorna inventário do usuário."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM inventario WHERE user_id = ? AND guild_id = ?",
            (str(user_id), str(guild_id))
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def inicializar_loja_padrao(guild_id: str):
    """Adiciona itens padrão à loja se estiver vazia."""
    itens = await get_loja(guild_id)
    if not itens:
        for item in config.LOJA_ITENS_PADRAO:
            await adicionar_item_loja(
                guild_id, item["nome"], item["preco"], item["descricao"], item["tipo"]
            )


# ── FUNÇÕES DE CONQUISTAS ─────────────────────────────────────

async def desbloquear_conquista(user_id: str, guild_id: str, conquista_nome: str) -> bool:
    """Desbloqueia uma conquista. Retorna True se foi nova."""
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute(
                "INSERT INTO conquistas (user_id, guild_id, conquista_nome) VALUES (?, ?, ?)",
                (str(user_id), str(guild_id), conquista_nome)
            )
            await db.commit()
            return True
        except Exception:
            return False


async def get_conquistas(user_id: str, guild_id: str) -> list:
    """Retorna conquistas do usuário."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM conquistas WHERE user_id = ? AND guild_id = ?",
            (str(user_id), str(guild_id))
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# ── FUNÇÕES DE POEMAS ─────────────────────────────────────────

async def salvar_poema(user_id: str, guild_id: str, conteudo: str):
    """Salva um poema do usuário."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO poemas (user_id, guild_id, conteudo) VALUES (?, ?, ?)",
            (str(user_id), str(guild_id), conteudo)
        )
        await db.commit()


async def get_poemas(user_id: str, guild_id: str) -> list:
    """Retorna poemas do usuário."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM poemas WHERE user_id = ? AND guild_id = ? ORDER BY data DESC",
            (str(user_id), str(guild_id))
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# ── FUNÇÕES DE CONFIGURAÇÃO DO SERVIDOR ──────────────────────

async def get_config_guild(guild_id: str) -> dict:
    """Retorna configurações do servidor."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM config_guild WHERE guild_id = ?",
            (str(guild_id),)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(row)
    
    # Criar config padrão se não existir
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO config_guild (guild_id) VALUES (?)",
            (str(guild_id),)
        )
        await db.commit()
    
    return {
        "guild_id": str(guild_id),
        "prefix": "!",
        "moeda_nome": "Pétalas",
        "canal_boas_vindas": None,
        "canal_logs": None,
        "mensagem_boas_vindas": None,
        "blacklist": "[]"
    }


async def atualizar_config_guild(guild_id: str, campo: str, valor):
    """Atualiza configuração do servidor."""
    campos_permitidos = ["prefix", "moeda_nome", "canal_boas_vindas", "canal_logs", "mensagem_boas_vindas", "blacklist"]
    if campo not in campos_permitidos:
        return
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            f"INSERT OR IGNORE INTO config_guild (guild_id) VALUES (?)",
            (str(guild_id),)
        )
        await db.execute(
            f"UPDATE config_guild SET {campo} = ? WHERE guild_id = ?",
            (valor, str(guild_id))
        )
        await db.commit()


# ── FUNÇÃO DE XP COOLDOWN ─────────────────────────────────────

async def pode_ganhar_xp(user_id: str, guild_id: str) -> bool:
    """Verifica se o usuário pode ganhar XP (cooldown)."""
    from datetime import datetime, timedelta
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT ultimo_xp FROM xp_cooldown WHERE user_id = ? AND guild_id = ?",
            (str(user_id), str(guild_id))
        ) as cursor:
            row = await cursor.fetchone()
        
        if not row:
            await db.execute(
                "INSERT INTO xp_cooldown (user_id, guild_id, ultimo_xp) VALUES (?, ?, ?)",
                (str(user_id), str(guild_id), datetime.utcnow().isoformat())
            )
            await db.commit()
            return True
        
        ultimo = datetime.fromisoformat(row[0])
        agora = datetime.utcnow()
        
        if agora - ultimo >= timedelta(seconds=config.XP_COOLDOWN):
            await db.execute(
                "UPDATE xp_cooldown SET ultimo_xp = ? WHERE user_id = ? AND guild_id = ?",
                (agora.isoformat(), str(user_id), str(guild_id))
            )
            await db.commit()
            return True
        
        return False