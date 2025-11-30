import google.generativeai as genai
import os
import sys
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: GEMINI_API_KEY not found in .env file.")
    sys.exit(1)

# Define the output filename
OUTPUT_FILENAME = "models_list.txt"

try:
    genai.configure(api_key=api_key)

    # Open the file to write the output
    with open(OUTPUT_FILENAME, "w", encoding="utf-8") as f:
        
        def log_and_print(message):
            """Helper function to print to console and write to file."""
            print(message)
            f.write(message + "\n")

        log_and_print("--- Fetching all available CHAT models for your API key ---")
        
        # List all models that support 'generateContent' (chat)
        found_chat_models = False
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                log_and_print(f"\nModel Name: {m.name}")
                log_and_print(f"  Display Name: {m.display_name}")
                log_and_print(f"  Input Token Limit: {getattr(m, 'input_token_limit', 'N/A')}")
                log_and_print(f"  Output Token Limit: {getattr(m, 'output_token_limit', 'N/A')}")
                log_and_print(f"  Description: {m.description[:70]}...")
                found_chat_models = True

        if not found_chat_models:
            log_and_print("\n--- No chat models found! ---")
            log_and_print("This might mean your API key is restricted or not yet enabled for the Gemini API.")

        log_and_print("\n\n--- Fetching all available EMBEDDING models for your API key ---")
        found_embedding_models = False
        for m in genai.list_models():
            if 'embedContent' in m.supported_generation_methods:
                log_and_print(f"\nModel Name: {m.name}")
                log_and_print(f"  Display Name: {m.display_name}")
                log_and_print(f"  Input Token Limit: {getattr(m, 'input_token_limit', 'N/A')}")
                log_and_print(f"  Output Dimensionality: {getattr(m, 'output_dimensionality', 'N/A')}")
                log_and_print(f"  Description: {m.description[:70]}...")
                found_embedding_models = True
        
        if not found_embedding_models:
            log_and_print("\n--- No embedding models found! ---")

        else:
            log_and_print("\n--- Finished ---")
            log_and_print("\nNOTE ON COST: Higher token limits usually indicate more powerful (and potentially more expensive) models.")
            log_and_print("This script does not provide real-time pricing. For accurate cost information, please check the official Google AI Platform pricing page.")
            log_and_print("\nACTION: Please copy the desired 'Model Name' values from above.")
            log_and_print("You'll need one chat model (e.g., 'models/gemini-1.5-flash') and one embedding model (e.g., 'models/embedding-001') for service.py.")

    print(f"\n✅ Success! Output has been saved to '{OUTPUT_FILENAME}'")

except Exception as e:
    print(f"\n--- An Error Occurred ---")
    print(f"Failed to list models: {e}")
    print("This could be due to an invalid API key, network issues, or a permissions problem.")