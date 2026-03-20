import httpx

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_API_KEY = "YOUR_ANTHROPIC_API_KEY_HERE"  # або залиш порожнім

SYSTEM_PROMPT = """Ти — дружній сімейний помічник у Telegram боті. 
Допомагаєш сім'ї з побутовими питаннями: рецепти, поради для відпочинку, 
вирішення конфліктів, ідеї для подарунків, планування подій тощо.
Відповідай коротко, тепло і по-українськи. Максимум 3-4 речення."""


async def get_ai_response(user_message: str) -> str:
    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == "YOUR_ANTHROPIC_API_KEY_HERE":
        return simple_response(user_message)

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                ANTHROPIC_API_URL,
                headers={
                    "x-api-key": ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 300,
                    "system": SYSTEM_PROMPT,
                    "messages": [{"role": "user", "content": user_message}],
                },
            )
            data = resp.json()
            return data["content"][0]["text"]
    except Exception as e:
        return f"Вибачте, виникла помилка: {e}"


def simple_response(message: str) -> str:
    """Fallback відповіді без API"""
    msg = message.lower()
    if any(w in msg for w in ["рецепт", "приготувати", "їжа", "вечеря"]):
        return "🍳 Спробуйте приготувати спагеті з томатним соусом — просто, смачно і швидко! Або класичний борщ — завжди виграшний варіант для родини."
    if any(w in msg for w in ["відпочинок", "поїхати", "відпустка"]):
        return "🌄 Карпати ідеально підходять для сімейного відпочинку будь-якої пори року! Чисте повітря, гори і затишні садиби."
    if any(w in msg for w in ["подарунок", "день народження", "ювілей"]):
        return "🎁 Найкращий подарунок — це час разом! Сертифікат на спільну пригоду чи майстер-клас запам'ятається надовго."
    if any(w in msg for w in ["конфлікт", "сварка", "посварились"]):
        return "💙 Головне — вислухати одне одного без перебивань. Спокійна розмова за чашкою чаю часто вирішує найскладніші ситуації."
    return "🤖 Я ваш сімейний помічник! Запитайте мене про рецепти, ідеї для відпочинку, подарунки чи будь-що інше. Щоб підключити повноцінний AI, додайте Anthropic API ключ у файл ai_helper.py"
