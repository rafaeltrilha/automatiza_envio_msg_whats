"""
shopee_to_instagram.py
- Busca os produtos mais vendidos na Shopee
- Gera uma imagem simples para Instagram e legenda (caption) com espaço para link de afiliado
"""

import requests
import time
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import textwrap
import os
import logging
import json

# Configuração do logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# -------- Configurações --------
SEARCH_QUERY = ""                # se vazio, fazemos busca por categoria/exemplo 'celular' ou 'fones bluetooth'
SEARCH_LIMIT = 30                # quantos resultados pegar do search
TOP_N = 4                        # quantos produtos final irão para o post (ex: 1 imagem grande + 3 miniaturas)
OUTPUT_DIR = "output_posts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Coloque aqui seu link de afiliado da Shopee
affiliate_link = "https://shopee.com.br"  # Substitua pelo seu link de afiliado

# Cabeçalhos básicos para a API da Shopee
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "X-API-SOURCE": "pc",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7"
}

import logging
from bs4 import BeautifulSoup
import json
import re

def search_items(query="", limit=30):
    """
    Usa a API da Shopee para buscar produtos mais vendidos
    """
    try:
        # API endpoint da Shopee para busca
        search_url = "https://shopee.com.br/api/v4/search/search_items"
        
        # Parâmetros de busca
        search_params = {
            'by': 'sales',  # Ordenar por vendas
            'limit': limit,
            'match_id': '',
            'newest': 0,
            'order': 'desc',
            'page_type': 'search',
            'scenario': 'PAGE_GLOBAL_SEARCH',
            'version': 2
        }
        
        if query:
            search_params['keyword'] = query
        
        logging.info(f"Buscando produtos com parâmetros: {search_params}")
        search_response = requests.get(
            search_url,
            params=search_params,
            headers=HEADERS,
            timeout=15
        )
        search_response.raise_for_status()
        
        # Salva a resposta para debug
        with open('debug_response.json', 'w', encoding='utf-8') as f:
            json.dump(search_response.json(), f, indent=2, ensure_ascii=False)
        
        # Processa os resultados
        search_results = search_response.json().get('items', [])
        logging.info(f"Encontrados {len(search_results)} resultados")
        
        items = []
        for item in search_results:
            try:
                item_basic = item.get('item_basic', {})
                processed_item = {
                    'id': str(item_basic.get('itemid')),
                    'title': item_basic.get('name'),
                    'price': float(item_basic.get('price') / 100000),  # Shopee prices are in smallest currency unit
                    'permalink': f"https://shopee.com.br/product/{item_basic.get('shopid')}/{item_basic.get('itemid')}",
                    'thumbnail': f"https://cf.shopee.com.br/file/{item_basic.get('image')}",
                    'picture': f"https://cf.shopee.com.br/file/{item_basic.get('image')}",
                    'sold_quantity': item_basic.get('historical_sold', 0)
                }
                items.append(processed_item)
                logging.info(f"Produto processado: {processed_item['title'][:50]}... - Vendidos: {processed_item['sold_quantity']}")
            except Exception as e:
                logging.error(f"Erro ao processar produto: {str(e)}")
                continue

        return items

    except Exception as e:
        logging.error(f"Erro ao buscar produtos: {str(e)}")
        return []
    try:
        # Atualiza o User-Agent para um mais realista
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
        }
        
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status()
        
        # Para debug, salva o HTML
        with open('debug_page.html', 'w', encoding='utf-8') as f:
            f.write(r.text)
            
        soup = BeautifulSoup(r.text, 'lxml')
        items = []
        
        # Procura os containers de produtos (testando diferentes seletores)
        products = soup.select('ol.items_container li') or \
                  soup.select('.ui-search-layout__item') or \
                  soup.select('.andes-card')
        
        logging.info(f"Encontrados {len(products)} produtos na página")
        
        for product in products[:limit]:
            try:
                # Tenta diferentes padrões de classes para encontrar as informações
                title = (
                    product.select_one('.ui-search-item__title') or
                    product.select_one('h2.ui-search-item__title') or
                    product.select_one('.ui-pdp-title')
                )
                
                price_elem = (
                    product.select_one('.price-tag-amount') or
                    product.select_one('.ui-search-price__second-line') or
                    product.select_one('.andes-money-amount')
                )
                
                link = product.select_one('a[href*="mercadolivre"]')
                img = product.select_one('img[data-src], img[src]')
                
                if title and price_elem and link:
                    # Extrai o preço (procura por números e vírgula)
                    price_text = price_elem.get_text(strip=True)
                    price_match = re.search(r'R?\$?\s*(\d+[.,]?\d*)', price_text)
                    if price_match:
                        price_str = price_match.group(1).replace('.', '').replace(',', '.')
                        price = float(price_str)
                    else:
                        price = 0.0
                    
                    # Pega a URL da imagem
                    img_url = None
                    if img:
                        img_url = img.get('data-src') or img.get('src')
                    
                    item = {
                        'id': link['href'].split('/')[-1] if '/' in link['href'] else None,
                        'title': title.get_text(strip=True),
                        'price': price,
                        'permalink': link['href'],
                        'thumbnail': img_url,
                    }
                    items.append(item)
                    logging.info(f"Produto encontrado: {item['title'][:50]}...")
                    
            except Exception as e:
                logging.error(f"Erro ao processar produto: {str(e)}")
                continue
        
        if not items:
            logging.warning("Nenhum produto encontrado com os seletores atuais")
            
        return items
        
    except Exception as e:
        logging.error(f"Erro ao buscar produtos: {str(e)}")
        return []


def get_item_details(item_id):
    """
    Pega dados completos do item usando a API da Shopee
    """
    try:
        url = f"https://shopee.com.br/api/v4/item/get"
        params = {
            'itemid': item_id,
            'shopid': None  # Será preenchido quando tivermos o shopid
        }
        
        # Primeiro, precisamos obter o shopid
        search_results = search_items(limit=1)
        for item in search_results:
            if str(item['id']) == str(item_id):
                params['shopid'] = item['permalink'].split('/')[-2]
                break
        
        if not params['shopid']:
            logging.error(f"Não foi possível encontrar o shopid para o item {item_id}")
            return None
        
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        r.raise_for_status()
        
        item_data = r.json().get('data', {})
        
        # Obtém imagens em alta resolução
        pictures = [{'url': f"https://cf.shopee.com.br/file/{img}"} 
                   for img in item_data.get('images', [])]
        
        result = {
            'sold_quantity': item_data.get('historical_sold', 0),
            'pictures': pictures if pictures else None
        }
        
        logging.info(f"Detalhes obtidos para {item_id}")
        return result
        
    except Exception as e:
        logging.error(f"Erro ao obter detalhes do produto {item_id}: {str(e)}")
        return None


# -------- Helpers de imagem e composição --------
def download_image(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return Image.open(BytesIO(r.content)).convert("RGB")


def create_instagram_image(products, out_path, canvas_size=(1080, 1080)):
    """
    Cria uma imagem quadrada 1080x1080:
    - produto 0 grande à esquerda/dentro
    - produtos 1..N miniaturas à direita/embaixo (simples montagem)
    """
    W, H = canvas_size
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    # Fonte (tente carregar uma fonte do sistema; se não, usa padrão)
    try:
        font_title = ImageFont.truetype("arial.ttf", 36)
        font_small = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font_title = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Posicionar imagem principal (produto 0)
    if len(products) == 0:
        return None
    main = download_image(products[0]["picture"])
    main = main.resize((int(W*0.62), H))  # ocupa ~62% largura
    canvas.paste(main, (0, 0))

    # Miniaturas
    mini_x = int(W*0.62) + 10
    mini_w = W - mini_x - 10
    mini_h_each = (H - 10) // max(1, len(products)-1)
    y = 5
    for p in products[1:]:
        try:
            img = download_image(p["picture"])
            img = img.resize((mini_w, mini_h_each - 8))
            canvas.paste(img, (mini_x, y))
            # small overlay text: price + sold_quantity
            price_text = f'R$ {p["price"]:.2f}'.replace('.', ',')
            sold_text = f'✓ {p.get("sold_quantity",0)} vendidos'
            draw.text((mini_x + 8, y + 8), price_text, font=font_small, fill=(255,255,255))
            draw.text((mini_x + 8, y + 30), sold_text, font=font_small, fill=(255,255,255))
        except Exception as e:
            print("Erro miniatura:", e)
        y += mini_h_each

    # Overlay: título e preço do produto principal
    title = products[0]["title"]
    price_main = f'R$ {products[0]["price"]:.2f}'.replace('.', ',')
    sold_main = f'✓ {products[0].get("sold_quantity",0)} vendidos'

    # Caixa semi-transparente para texto
    overlay_h = 140
    overlay = Image.new("RGBA", (int(W*0.62), overlay_h), (0,0,0,160))
    canvas.paste(overlay, (0, H - overlay_h), overlay)

    # Escrever texto
    title_wrapped = textwrap.fill(title, width=26)
    draw.multiline_text((10, H - overlay_h + 10), title_wrapped, font=font_title, fill=(255,255,255))
    draw.text((10, H - 36), price_main + "   " + sold_main, font=font_small, fill=(255,255,255))

    canvas.save(out_path, format="JPEG", quality=90)
    return out_path


# -------- Monta caption para Instagram --------
def build_caption(products, affiliate_link, include_hashtags=True):
    """
    Gera uma legenda para o Instagram com os produtos e link de afiliado
    """
    lines = []
    lines.append("🔥 TOP produtos mais vendidos na Shopee")
    lines.append("")
    # lista resumo
    for i, p in enumerate(products[:TOP_N]):
        lines.append(f"{i+1}. {p['title'][:60]} • R$ {p['price']:.2f}".replace('.', ','))
    lines.append("")
    lines.append("Quer comprar? Use o link abaixo e me ajuda (sou afiliado):")
    lines.append(affiliate_link)
    lines.append("")
    lines.append("🔔 Curtiu? Salva, compartilha e marca alguém que precisa ver isso!")
    if include_hashtags:
        lines.append("#achadinhos #promoção #shopee #oferta #afiliado")
    return "\n".join(lines)





# Exportar funções e variáveis que serão usadas em outros módulos
__all__ = [
    'search_items',
    'get_item_details',
    'create_instagram_image',
    'build_caption',
    'SITE',
    'SEARCH_QUERY',
    'SEARCH_LIMIT',
    'TOP_N',
    'OUTPUT_DIR',
    'affiliate_link'
]