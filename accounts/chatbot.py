from openai import OpenAI
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def get_bot_response(message):
    try:
        # Initialize the client with your API key
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        # Make the API call with the new client
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful educational AI assistant. Provide clear, concise answers."},
                {"role": "user", "content": message}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        # Get the response content
        if response.choices and response.choices[0].message:
            return response.choices[0].message.content.strip()
        else:
            logger.error("Empty response from OpenAI")
            return "I apologize, but I couldn't generate a response. Please try again."
            
    except Exception as e:
        logger.error(f"OpenAI error: {str(e)}")
        error_message = str(e)
        if "auth" in error_message.lower():
            return "Authentication error. Please contact support."
        elif "rate" in error_message.lower():
            return "The service is currently busy. Please try again in a moment."
        else:
            return "Sorry, I couldn't process your request. Please try again."