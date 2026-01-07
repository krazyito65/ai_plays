from src.agent import PokemonAgent
import logging

if __name__ == "__main__":
    try:
        agent = PokemonAgent()
        agent.run()
    except Exception as e:
        logging.exception("Fatal error in main loop")
