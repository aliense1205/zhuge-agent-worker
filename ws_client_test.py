import asyncio
import websockets
import json
import logging

# 设置日志，方便调试
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

USER_ID = 101 

async def connect_and_listen():
    # 【最终修复】使用最稳定的 localhost 地址
    uri = f"ws://localhost:8000/ws/v1/chat/{USER_ID}"
    logging.info(f"Connecting to WebSocket: {uri}")
    
    for attempt in range(1, 6):
        try:
            async with websockets.connect(uri, ping_interval=20, ping_timeout=10, close_timeout=10) as websocket:
                logging.info(f"✅ WebSocket connected successfully! Listening for Agent replies...")
                while True:
                    message = await websocket.recv()
                    
                    try:
                        reply = json.loads(message)
                        formatted_reply = json.dumps(reply, indent=4, ensure_ascii=False)
                    except json.JSONDecodeError:
                        formatted_reply = message
                        
                    print("\n" + "=" * 60)
                        
                    if "Agent Error" in formatted_reply:
                         print(f"🛑 RECEIVED AGENT ERROR (LLM FAILED):\n{formatted_reply}")
                    else:
                         print(f"🔥 RECEIVED REAL-TIME AGENT REPLY:\n{formatted_reply}")
                         
                    print("=" * 60 + "\n")

        except ConnectionRefusedError:
            logging.warning(f"Attempt {attempt}: Connection refused. Retrying in 2 seconds...")
            if attempt == 5:
                logging.error("Failed to connect after 5 attempts.")
                break
            await asyncio.sleep(2)
        except Exception as e:
            logging.error(f"WebSocket Client Error: {e}")
            break

if __name__ == "__main__":
    asyncio.run(connect_and_listen())