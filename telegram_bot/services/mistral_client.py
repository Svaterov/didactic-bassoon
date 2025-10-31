from mistralai import Mistral
import logging
from config import Config

logger = logging.getLogger(__name__)

class MistralClient:
    def __init__(self):
        self.client = Mistral(api_key=Config.MISTRAL_API_KEY)
        self.model = "mistral-tiny"
    
    async def generate_response(self, prompt, context=None):
        try:
            full_prompt = f"Контекст: {context}\n\nЗапрос: {prompt}" if context else prompt
            
            response = self.client.chat.complete(
                model=self.model,
                messages=[{"role": "user", "content": full_prompt}],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating response with Mistral: {e}")
            return "Извините, произошла ошибка при обработке вашего запроса."
    
    async def check_profanity(self, text):
        try:
            prompt = f"Проверь этот текст на наличие мата, оскорблений или запрещенного контента. Ответь только 'YES' если есть проблемы или 'NO' если текст нормальный: {text}"
            
            response = self.client.chat.complete(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=0.1
            )
            
            result = response.choices[0].message.content.strip().upper()
            return "YES" in result
            
        except Exception as e:
            logger.error(f"Error checking profanity: {e}")
            return False