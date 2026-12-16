
import asyncio
import os
import secrets
import websockets

# Clé temporaire à remplacer par une vraie clé secrète
ACCESS_TOKEN = os.environ.get("REMOTE_ASSIST_TOKEN")

if not ACCESS_TOKEN:
    raise RuntimeError(
        "Définis la variable REMOTE_ASSIST_TOKEN avant de lancer le serveur."
    )

clients = set()


async def handler(websocket):
    token = websocket.request.headers.get("Authorization", "")

    if not secrets.compare_digest(token, f"Bearer {ACCESS_TOKEN}"):
        await websocket.close(code=1008, reason="Accès refusé")
        return

    clients.add(websocket)
    print(f"Client connecté : {len(clients)}")

    try:
        async for message in websocket:
            # Relais de messages uniquement : aucune commande système.
            for other in list(clients):
                if other is not websocket:
                    await other.send(message)
    except websockets.ConnectionClosed:
        pass
    finally:
        clients.discard(websocket)
        print(f"Client déconnecté : {len(clients)}")


async def main():
    async with websockets.serve(
        handler,
        "127.0.0.1",
        8765,
        max_size=64 * 1024,
    ):
        print("Serveur de test actif sur 127.0.0.1:8765")
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
