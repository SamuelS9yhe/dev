# ╔══════════════════════════════════════════════════════════════╗
# ║              CONFIGURAÇÕES DO BOT SAYURI 🌸                 ║
# ║   Edite este arquivo para personalizar completamente o bot  ║
# ╚══════════════════════════════════════════════════════════════╝

# ── IDENTIDADE DO BOT ─────────────────────────────────────────
BOT_NAME = "Sayuri"                       # Nome do bot
BOT_PREFIX = "!"                          # Prefixo dos comandos (ex: !, s!, >, etc.)
BOT_STATUS = "Escrevendo poemas... 🌸"    # Status exibido no Discord

# ── MOEDA VIRTUAL ─────────────────────────────────────────────
MOEDA_NOME = "Pétalas"      # Nome da moeda virtual
MOEDA_EMOJI = "🌸"           # Emoji da moeda
MOEDA_INICIAL = 500          # Moedas que o usuário recebe ao se registrar
DAILY_REWARD = 200           # Recompensa do comando !daily
WORK_REWARD_MIN = 50         # Mínimo de moedas ao usar !work
WORK_REWARD_MAX = 200        # Máximo de moedas ao usar !work
WORK_COOLDOWN = 3600         # Cooldown do !work em segundos (3600 = 1 hora)
DAILY_COOLDOWN = 86400       # Cooldown do !daily em segundos (86400 = 24 horas)

# ── CORES DOS EMBEDS ──────────────────────────────────────────
COR_PRIMARIA = 0xFF85A1      # Rosa pastel — cor principal dos embeds
COR_SUCESSO = 0x98FF98       # Verde claro — embeds de sucesso/vitória
COR_ERRO = 0xFF6B6B          # Vermelho suave — embeds de erro/derrota
COR_AVISO = 0xFFD700         # Dourado — embeds de aviso
COR_INFO = 0xADD8E6          # Azul claro — embeds informativos
COR_RANKING = 0xFFD1DC       # Rosa claro — embeds de ranking

# ── SISTEMA DE APOSTAS ────────────────────────────────────────
APOSTA_MINIMA = 10           # Valor mínimo para apostar
APOSTA_MAXIMA = 10000        # Valor máximo para apostar
MULTIPLICADOR_JACKPOT = 50   # Multiplicador do jackpot no slots (3x 🌸)
MULTIPLICADOR_DADO = 5       # Multiplicador ao acertar o dado
MULTIPLICADOR_ADIVINHE = 8   # Multiplicador ao adivinhar o número
TENTATIVAS_ADIVINHE = 3      # Número de tentativas no !adivinhe

# ── SISTEMA DE NÍVEIS ─────────────────────────────────────────
XP_POR_MENSAGEM = 5          # XP ganho por mensagem enviada
XP_COOLDOWN = 60             # Cooldown para ganhar XP (segundos)
NIVEL_MULTIPLICADOR = 100    # XP necessário = nível * multiplicador

# ── SISTEMA DE ROUBO ──────────────────────────────────────────
ROUBO_CHANCE_SUCESSO = 40    # Porcentagem de chance de sucesso no roubo
ROUBO_MULTA_FALHA = 100      # Multa em caso de falha no roubo
ROUBO_COOLDOWN = 7200        # Cooldown do roubo em segundos (2 horas)
ROUBO_MINIMO = 100           # Vítima precisa ter pelo menos X moedas

# ── PESCA ─────────────────────────────────────────────────────
PESCA_COOLDOWN = 1800        # Cooldown da pesca (30 minutos)
PESCA_RECOMPENSA_MIN = 20    # Mínimo de pétalas ao pescar
PESCA_RECOMPENSA_MAX = 150   # Máximo de pétalas ao pescar

# ── MINERAÇÃO ─────────────────────────────────────────────────
MINERAR_COOLDOWN = 3600      # Cooldown de mineração (1 hora)
MINERAR_RECOMPENSA_MIN = 30  # Mínimo de pétalas ao minerar
MINERAR_RECOMPENSA_MAX = 200 # Máximo de pétalas ao minerar

# ── CORRIDA DE CAVALOS ────────────────────────────────────────
CAVALOS_NOMES = [
    "Flor de Cereja 🌸",
    "Poema Eterno 📖",
    "Laço de Seda 🎀",
    "Estrela Cadente ⭐",
    "Amor Secreto 💕"
]
CORRIDA_MULTIPLICADOR = 4    # Multiplicador de ganho na corrida

# ── BLACKJACK ─────────────────────────────────────────────────
BJ_TIMEOUT = 60              # Segundos antes do timeout no blackjack
BJ_DEALER_MINIMO = 17        # Dealer para de comprar com esta pontuação

# ── CONQUISTAS ────────────────────────────────────────────────
CONQUISTAS = {
    "bem_vindo": {
        "nome": "🌸 Bem-vindo ao Clube",
        "descricao": "Registrou-se no bot",
        "emoji": "🌸"
    },
    "primeiro_lucro": {
        "nome": "💰 Primeiro Lucro",
        "descricao": "Ganhou a primeira aposta",
        "emoji": "💰"
    },
    "jackpot": {
        "nome": "🎰 Sortudo",
        "descricao": "Ganhou o jackpot no slots",
        "emoji": "🎰"
    },
    "milionario": {
        "nome": "📈 Milionário",
        "descricao": "Acumulou 1.000.000 de Pétalas",
        "emoji": "📈"
    },
    "escritor": {
        "nome": "📖 Escritor",
        "descricao": "Salvou 5 poemas no perfil",
        "emoji": "📖"
    },
    "campeao": {
        "nome": "🏆 Campeão",
        "descricao": "Ficou em 1º lugar no ranking",
        "emoji": "🏆"
    },
    "tragedia": {
        "nome": "💔 Tragédia",
        "descricao": "Perdeu 10 apostas seguidas",
        "emoji": "💔"
    },
    "certeiro": {
        "nome": "🎯 Certeiro",
        "descricao": "Acertou o número exato na roleta",
        "emoji": "🎯"
    }
}

# ── LOJA PADRÃO ───────────────────────────────────────────────
LOJA_ITENS_PADRAO = [
    {
        "nome": "Membro do Clube",
        "preco": 5000,
        "descricao": "Título exclusivo de membro do Clube da Literatura",
        "tipo": "titulo"
    },
    {
        "nome": "Rosa Eterna",
        "preco": 2000,
        "descricao": "Moldura de avatar especial com rosas",
        "tipo": "moldura"
    },
    {
        "nome": "Boost de XP (1h)",
        "preco": 1000,
        "descricao": "Dobra o XP ganho por 1 hora",
        "tipo": "boost"
    },
    {
        "nome": "Poema Raro #001",
        "preco": 10000,
        "descricao": "Poema colecionável ultra raro 'A Primeira Flor'",
        "tipo": "colecao"
    },
    {
        "nome": "Cor Pastel",
        "preco": 3000,
        "descricao": "Cor rosa pastel exclusiva para o seu perfil",
        "tipo": "cor"
    }
]

# ── SLOTS: EMOJIS E MULTIPLICADORES ──────────────────────────
SLOTS_EMOJIS = ["🌸", "📖", "✏️", "🎀", "💕", "⭐"]
SLOTS_MULTIPLICADORES = {
    "🌸🌸🌸": 50,    # JACKPOT!
    "📖📖📖": 20,
    "💕💕💕": 15,
    "🎀🎀🎀": 10,
    "⭐⭐⭐": 8,
    "✏️✏️✏️": 5,
    "par": 2          # Qualquer par de iguais
}

# ── TRABALHOS DO !work ─────────────────────────────────────────
TRABALHOS = [
    "escreveu um poema para o clube e recebeu {valor} {moeda}",
    "decorou o salão com flores de cereja e ganhou {valor} {moeda}",
    "organizou a biblioteca do clube e foi recompensada com {valor} {moeda}",
    "ensinou uma aula de caligrafia e recebeu {valor} {moeda}",
    "pintou um mural floral e ganhou {valor} {moeda}",
    "copiou manuscritos antigos e foi paga com {valor} {moeda}",
    "leu poesias para crianças e recebeu {valor} {moeda}",
    "fez origamis de flores e vendeu por {valor} {moeda}",
    "tocou música no clube e arrecadou {valor} {moeda}",
    "escreveu cartas de amor anônimas e ganhou {valor} {moeda}"
]

# ── MENSAGENS TEMÁTICAS ───────────────────────────────────────
FRASES_VITORIA = [
    "Ahh~ você ganhou! Que poema lindo seria esse momento... 🌸",
    "Incrível! Você deve ser um dos membros mais talentosos do clube!",
    "Parabéns~ Sayuri sorri para você com as bochechas coradas 💕",
    "Os astros estavam alinhados a seu favor hoje~ ✨",
    "Que sorte encantadora! O clube vibra com sua energia! 🎀"
]

FRASES_DERROTA = [
    "Oh... que pena. Mas toda história tem seus capítulos tristes... 📖",
    "Não desanime! Até os poemas mais belos têm estrofes melancólicas~",
    "Sayuri suspira suavemente... mas você pode tentar de novo! 🌸",
    "A sorte é como uma pétala ao vento... às vezes escapa dos dedos~ 🍃",
    "Cada derrota é uma estrofe na poesia da sua jornada... 💔"
]

FRASES_SAYURI = [
    "Sayuri ajeita os cabelos e sorri timidamente~ 🌸",
    "...às vezes eu escrevo poemas sobre momentos como este.",
    "O clube da literatura está sempre aberto para almas gentis~ 💕",
    "Você sabia que cada pétala de cereja tem uma história? 📖",
    "Sayuri olha pela janela e suspira melancolicamente... 🍃",
    "Tudo que existe merece ser transformado em poesia~ ✏️",
    "A primavera sempre retorna, assim como a esperança~ 🌸",
    "Sayuri corou levemente ao te ver aqui... 💕"
]

FRASES_BOM_DIA = [
    "Bom dia~ 🌸 Que este dia seja suave como pétalas de cereja!",
    "Ohayou~ Sayuri já está escrevendo o poema da manhã para você! 📖",
    "Um novo dia, uma nova estrofe na sua história~ 🌸"
]

FRASES_BOA_NOITE = [
    "Boa noite~ 🌙 Que seus sonhos sejam poéticos e doces...",
    "Oyasumi~ Sayuri vai velar seus sonhos esta noite 💕🌸",
    "Descanse bem... a primavera te espera amanhã~ 🌸🍃"
]

CONSELHOS_SAYURI = [
    "As flores mais bonitas crescem entre as pedras... assim como você~ 🌸",
    "Um poema inacabado ainda é mais lindo que o silêncio~ 📖",
    "Sorria hoje — alguém pode estar escrevendo sobre você~ 💕",
    "A chuva nutre as flores que nós amamos... pense nisso~ 🍃",
    "Cada passo que você dá é o verso de uma epopeia~ ✨"
]

POEMAS_SAYURI = [
    "Pétalas caem\nSilenciosas como segredos\nO clube sorri~ 🌸",
    "Tinta no papel\nSentimentos sem palavras\nPoesia é isso~ 📖",
    "Flores de cereja\nDançam no vento da tarde\nEu penso em você~ 💕",
    "A primavera chegou\nTrazendo perfume e cor\nComo seu sorriso~ 🌸",
    "Caneta e papel\nO coração que transborda\nArte que cura~ ✏️"
]

HUMORES_SAYURI = [
    "😊 Sayuri está feliz hoje! As flores estão especialmente bonitas~",
    "🌸 Sayuri se sente inspirada... um poema está surgindo!",
    "💕 Sayuri está com saudade de alguém... mas não vai dizer quem~",
    "📖 Sayuri está pensativa... mergulhada em um livro antigo.",
    "🍃 Sayuri está melancólica hoje... mas de um jeito poeticamente lindo.",
    "✨ Sayuri está animada! Algo especial vai acontecer hoje, ela sente!"
]

RESPOSTAS_8BALL = [
    "As pétalas dizem... SIM~ 🌸",
    "O clube acredita que sim! 💕",
    "Sayuri sorri e acena com a cabeça~ ✨",
    "Os poemas antigos apontam que... talvez~ 📖",
    "Hmm... Sayuri não tem certeza... 🤔",
    "O vento das pétalas sussurra: não~ 🍃",
    "Infelizmente... as flores dizem que não~ 💔",
    "Sayuri fecha os olhos e sente... que não vai acontecer~ 🌸",
    "O futuro é nebuloso como névoa matinal... tente novamente~ 🌫️",
    "Os astros precisam se alinhar primeiro... 🌟"
]