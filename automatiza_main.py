import os
import time
import logging
from typing import List, Dict
from automatiza_functions import (
    search_items,
    get_item_details,
    create_instagram_image,
    build_caption,
    SEARCH_QUERY,
    SEARCH_LIMIT,
    TOP_N,
    OUTPUT_DIR,
    affiliate_link
)

logger = logging.getLogger(__name__)

def main():
    items = []  # Movido para fora do try
    try:
        logger.info("Iniciando busca de produtos...")
        
        # Validar diretório de saída
        if not os.access(OUTPUT_DIR, os.W_OK):
            raise PermissionError(f"Sem permissão de escrita no diretório: {OUTPUT_DIR}")

        # Buscar produtos
        results = search_items(SEARCH_QUERY, limit=SEARCH_LIMIT)
        logger.info(f"Resultados encontrados: {len(results)}")

        if not results:
            logger.warning("Nenhum resultado encontrado")
            return

        # Obter detalhes dos produtos
        logger.info("Obtendo detalhes dos produtos...")
        for r in results:
            item_id = r.get("id")
            try:
                details = get_item_details(item_id)
                if details:
                    item = {
                        "id": item_id,
                        "title": r.get("title"),
                        "price": r.get("price") or details.get("price", 0),
                        "permalink": r.get("permalink"),
                        "picture": (details.get("pictures") or [{"url": r.get("thumbnail")}])[0]["url"],
                        "sold_quantity": details.get("sold_quantity", 0)
                    }
                    items.append(item)
                time.sleep(0.3)  # Rate limiting
            except Exception as e:
                logger.error(f"Erro ao obter detalhes do item {item_id}: {str(e)}")
                continue
        
        if not items:
            logger.error("Nenhum produto com detalhes foi obtido")
            return
            
    except Exception as e:
        logger.error(f"Erro durante a execução: {str(e)}")
        return

    try:
        # ordenar por sold_quantity desc
        items_sorted = sorted(items, key=lambda x: x.get("sold_quantity", 0), reverse=True)
        top_products = items_sorted[:TOP_N]
        logger.info("Top produtos:")
        for p in top_products:
            logger.info(f"{p['title']} - {p['sold_quantity']}")

        # gerar imagem
        timestamp = int(time.time())
        out_img = os.path.join(OUTPUT_DIR, f"ml_post_{timestamp}.jpg")
        if create_instagram_image(top_products, out_img):
            logger.info(f"Imagem gerada em: {out_img}")
        else:
            logger.error("Falha ao gerar imagem")
            return

        # gerar caption
        caption = build_caption(top_products, affiliate_link)
        out_meta = os.path.join(OUTPUT_DIR, f"ml_post_{timestamp}.txt")
        try:
            with open(out_meta, "w", encoding="utf-8") as f:
                f.write(caption)
            logger.info(f"Legenda salva em: {out_meta}")
        except IOError as e:
            logger.error(f"Erro ao salvar legenda: {str(e)}")
            return

        logger.info("\nPRONTO. Revisar imagem e legenda antes de publicar.")
        logger.info("Legenda:\n%s", caption)
    except Exception as e:
        logger.error(f"Erro ao processar resultados: {str(e)}")
        return

if __name__ == "__main__":
    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    main()