import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Configurações gerais
SITE = "MLB"                     # Mercado Livre Brasil (MLB)
SEARCH_QUERY = ""                # Query de busca (ex: 'celular' ou 'fones bluetooth')
SEARCH_LIMIT = 30                # Quantidade de resultados na busca
TOP_N = 4                        # Quantidade de produtos no post final
OUTPUT_DIR = "output_posts"      # Diretório para salvar as imagens e legendas
REQUEST_TIMEOUT = 15             # Timeout para requisições em segundos
RATE_LIMIT_DELAY = 0.3          # Delay entre requisições em segundos

# Configurações de API e autenticação
AFFILIATE_LINK = os.getenv('ML_AFFILIATE_LINK', 'https://mercadolivre.com/sec/2rjxEQr')
USER_AGENT = "Mozilla/5.0 (compatible; bot/1.0; +https://seusite.example)"

# Configurações de imagem
CANVAS_SIZE = (1080, 1080)       # Tamanho da imagem do Instagram
IMAGE_QUALITY = 90               # Qualidade da imagem JPEG (0-100)

# Criação do diretório de saída
os.makedirs(OUTPUT_DIR, exist_ok=True)