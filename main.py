import asyncio
import argparse
import logging
from aiopath import AsyncPath
import aioshutil

# Налаштування логування
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def copy_file(file_path: AsyncPath, output_folder: AsyncPath):
    """Асинхронно копіює файл у відповідну підпапку на основі розширення."""
    try:
        # Отримуємо розширення файлу (без крапки)
        extension = file_path.suffix[1:].lower() if file_path.suffix else "no_extension"
        
        # Створюємо шлях до цільової папки
        destination_dir = output_folder / extension
        
        # Створюємо папку, якщо вона не існує
        await destination_dir.mkdir(parents=True, exist_ok=True)
        
        # Формуємо шлях до цільового файлу
        destination_file = destination_dir / file_path.name
        
        # Копіюємо файл
        await aioshutil.copyfile(file_path, destination_file)
        logger.info(f"Скопійовано: {file_path.name} -> {destination_dir}")
        
    except Exception as e:
        logger.error(f"Помилка при копіюванні файлу {file_path}: {e}")

async def read_folder(source_folder: AsyncPath, output_folder: AsyncPath):
    """Рекурсивно читає папку та запускає копіювання файлів."""
    tasks = []
    try:
        async for item in source_folder.rglob('*'):
            if await item.is_file():
                # Створюємо асинхронне завдання для кожного файлу
                tasks.append(copy_file(item, output_folder))
        
        # Чекаємо на завершення всіх завдань копіювання
        if tasks:
            await asyncio.gather(*tasks)
        else:
            logger.warning("У вихідній папці не знайдено файлів.")
            
    except Exception as e:
        logger.error(f"Помилка при читанні папки {source_folder}: {e}")

async def main():
    # Обробка аргументів командного рядка
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширенням")
    parser.add_argument("--source", "-s", required=True, help="Шлях до вихідної папки")
    parser.add_argument("--output", "-o", default="dist", help="Шлях до цільової папки (дефолт: dist)")
    
    args = parser.parse_args()
    
    source_path = AsyncPath(args.source)
    output_path = AsyncPath(args.output)

    # Перевірка наявності вихідної папки
    if not await source_path.exists() or not await source_path.is_dir():
        logger.error(f"Вихідна папка '{args.source}' не існує або не є директорією.")
        return

    logger.info(f"Починаємо сортування з '{source_path}' до '{output_path}'...")
    await read_folder(source_path, output_path)
    logger.info("Сортування завершено успішно.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Процес зупинено користувачем.")