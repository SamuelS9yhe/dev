# 🌸 Sayuri Bot — Clube da Literatura

> *Um bot de Discord fofo com tema poético, sistema de economia, apostas e muito mais~ 💕*

---

## ✨ Funcionalidades

| Módulo | Comandos |
|--------|----------|
| 💰 **Economia** | saldo, daily, work, pagar, roubar, loja, comprar, inventario |
| 🎰 **Apostas** | slots, blackjack, dado, moeda, adivinhe, corrida, roleta, duelo |
| 🎮 **Jogos** | trivia, 8ball, rps, wordle, pescar, minerar |
| 👤 **Perfil** | perfil, sobremim, titulo, poema, conquistas |
| 💕 **Social** | abracar, beijar, tapa, confete, elogiar, casamento, clima |
| 🏆 **Ranking** | top, toplevel, topgamblers, meurank |
| 🌸 **Sayuri** | sayuri fale, sayuri poema, sayuri humor, sayuri conselho |
| 🔧 **Admin** | addmoedas, removermoedas, resetaruser, setprefix, setcanal... |

---

## 🚀 Instalação Rápida

### 1. Pré-requisitos
- Python 3.10 ou superior
- pip atualizado

### 2. Instalar dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar o token
Crie (ou edite) o arquivo `.env`:
```
DISCORD_TOKEN=seu_token_aqui
```

### 4. Personalizar (opcional)
Edite o `config.py` para mudar:
- Nome e prefixo do bot
- Nome e emoji da moeda
- Cores dos embeds
- Valores de economia
- Frases temáticas

### 5. Rodar
```bash
python main.py
```

Se aparecer `🌸 Sayuri está online!`, funcionou!

---

## 🤖 Criar o Bot no Discord

1. Acesse [discord.com/developers/applications](https://discord.com/developers/applications)
2. **New Application** → dê um nome
3. Vá em **Bot** → **Add Bot** → copie o Token
4. Em **Privileged Gateway Intents**, ative:
   - ✅ Presence Intent
   - ✅ Server Members Intent
   - ✅ Message Content Intent
5. Em **OAuth2** → **URL Generator**:
   - Scopes: `bot`, `applications.commands`
   - Permissions: `Send Messages`, `Embed Links`, `Attach Files`, `Read Message History`, `Add Reactions`, `Manage Roles`, `Manage Messages`
6. Copie a URL e acesse para convidar o bot

---

## ☁️ Hospedagem Gratuita

### Railway.app (Recomendado)
1. Crie conta em [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub Repo**
3. Adicione a variável `DISCORD_TOKEN`
4. Bot online 24/7!

### Render.com
1. **New** → **Background Worker**
2. **Start Command:** `python main.py`
3. Adicione `DISCORD_TOKEN` nas variáveis

### Oracle Cloud (Grátis permanente)
```bash
screen -S sayuri
python main.py
# Ctrl+A, D para sair
```

---

## ⚙️ Configuração do Servidor

Após convidar o bot, configure no Discord:

```
!setcanal boasvindas #boas-vindas    → Canal de boas-vindas
!setcanal logs #logs                  → Canal de logs
!setprefix s!                         → Mudar prefixo para s!
!boasvindas Bem-vindo {user}!        → Mensagem de boas-vindas
!additem "VIP" 5000 titulo "Cargo VIP"  → Adicionar item à loja
```

---

## 📁 Estrutura do Projeto

```
sayuri-bot/
├── main.py              # Arquivo principal
├── config.py            # ⚙️ Todas as configurações
├── .env                 # 🔑 Token (não compartilhe!)
├── requirements.txt     # Dependências
├── database/
│   └── db.py           # Banco de dados SQLite
└── cogs/
    ├── economia.py      # 💰 Sistema de moedas
    ├── apostas.py       # 🎰 Jogos de apostas
    ├── jogos.py         # 🎮 Minijogos
    ├── perfil.py        # 👤 Perfis
    ├── social.py        # 💕 Comandos sociais
    ├── admin.py         # 🔧 Administração
    ├── ranking.py       # 🏆 Rankings
    └── personalidade.py # 🌸 Personalidade e auto-respostas
```

---

## 🎮 Exemplos de Uso

```
!saldo              → Ver suas Pétalas
!daily              → Coletar recompensa diária
!slots 100          → Jogar 100 Pétalas no caça-níqueis
!blackjack 500      → Jogar blackjack
!corrida 200 3      → Apostar no cavalo 3
!perfil             → Ver seu perfil
!sayuri poema       → Sayuri escreve um poema
!casamento @alguém  → Pedir em casamento virtual
```

---

*🌸 Feito com amor para o Clube da Literatura*